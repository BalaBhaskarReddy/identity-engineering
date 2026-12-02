// Lab 37 -- Cryptographic workbench for identity engineers (Java part).
//
// Run with the source launcher (JDK 21 or later):   java CryptoWorkbench.java
// Exit status 1 if any check does not behave as the chapter describes.
//
// Uses only the JDK's own providers (SunEC, SunJCE). Keys are generated per run.
// Teaching code: it shows behaviour, it is not a library to copy into production.

import java.math.BigInteger;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.security.interfaces.ECPublicKey;
import java.security.spec.ECGenParameterSpec;
import java.util.ArrayList;
import java.util.List;
import javax.crypto.*;
import javax.crypto.spec.GCMParameterSpec;
import javax.crypto.spec.SecretKeySpec;

public class CryptoWorkbench {

    static int failed = 0;
    static final SecureRandom RNG = new SecureRandom();
    static final BigInteger P256_N =
            new BigInteger("FFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551", 16);

    static void check(String id, String title, boolean ok, String facts) {
        if (!ok) failed++;
        System.out.printf("%s %s  %s%n      %s%n", id, ok ? "PASS" : "FAIL", title, facts);
    }

    static byte[] utf8(String s) { return s.getBytes(StandardCharsets.UTF_8); }

    static boolean verify(String alg, PublicKey k, byte[] data, byte[] sig) throws GeneralSecurityException {
        Signature v = Signature.getInstance(alg);
        v.initVerify(k);
        v.update(data);
        try {
            return v.verify(sig);
        } catch (SignatureException e) {   // malformed encodings are rejections too
            return false;
        }
    }

    static byte[] sign(String alg, PrivateKey k, byte[] data) throws GeneralSecurityException {
        Signature s = Signature.getInstance(alg);
        s.initSign(k, RNG);
        s.update(data);
        return s.sign();
    }

    /** DER SEQUENCE { INTEGER r, INTEGER s } for small, non-negative r and s (enough for this lab). */
    static byte[] der(BigInteger r, BigInteger s) {
        byte[] rb = r.toByteArray(), sb = s.toByteArray();
        byte[] out = new byte[6 + rb.length + sb.length];
        int i = 0;
        out[i++] = 0x30; out[i++] = (byte) (4 + rb.length + sb.length);
        out[i++] = 0x02; out[i++] = (byte) rb.length; System.arraycopy(rb, 0, out, i, rb.length); i += rb.length;
        out[i++] = 0x02; out[i++] = (byte) sb.length; System.arraycopy(sb, 0, out, i, sb.length);
        return out;
    }

    public static void main(String[] args) throws Exception {
        System.out.println("Lab 37 Java workbench -- " + System.getProperty("java.vendor") + " " + System.getProperty("java.version"));

        // J01 Ed25519
        KeyPair ed = KeyPairGenerator.getInstance("Ed25519").generateKeyPair();
        byte[] msg = utf8("{\"iss\":\"https://idp.enterprise-one.test\",\"sub\":\"asha\"}");
        byte[] edSig = sign("Ed25519", ed.getPrivate(), msg);
        check("J01", "[shows correct practice] Ed25519 sign and verify; a changed message is rejected",
                verify("Ed25519", ed.getPublic(), msg, edSig) && !verify("Ed25519", ed.getPublic(), utf8("tampered"), edSig),
                "signature bytes: " + edSig.length);

        // J02 ECDSA P-256
        KeyPairGenerator ecg = KeyPairGenerator.getInstance("EC");
        ecg.initialize(new ECGenParameterSpec("secp256r1"));
        KeyPair ec = ecg.generateKeyPair();
        byte[] ecSig = sign("SHA256withECDSA", ec.getPrivate(), msg);
        byte[] ecSig2 = sign("SHA256withECDSA", ec.getPrivate(), msg);
        check("J02", "[shows correct practice] ECDSA P-256 sign and verify; two signatures of the same message differ (random nonce)",
                verify("SHA256withECDSA", ec.getPublic(), msg, ecSig) && !java.util.Arrays.equals(ecSig, ecSig2),
                "DER signature bytes: " + ecSig.length + " (variable); P1363 form is 64");

        // J03 CVE-2022-21449 regression test: r = s = 0 must never verify
        byte[] zeroP1363 = new byte[64];
        byte[] zeroDer = der(BigInteger.ZERO, BigInteger.ZERO);
        boolean p1363 = verify("SHA256withECDSAinP1363Format", ec.getPublic(), msg, zeroP1363);
        boolean derOk = verify("SHA256withECDSA", ec.getPublic(), msg, zeroDer);
        check("J03", "[regression check] Psychic-signature regression test (CVE-2022-21449): r = s = 0 is rejected",
                !p1363 && !derOk, "accepted in P1363 form: " + p1363 + "; accepted in DER form: " + derOk);

        // J04 Malleability: (r, n - s) -- record what this JDK does
        Signature p1363Signer = Signature.getInstance("SHA256withECDSAinP1363Format");
        p1363Signer.initSign(ec.getPrivate(), RNG);
        p1363Signer.update(msg);
        byte[] rs = p1363Signer.sign();
        BigInteger r = new BigInteger(1, java.util.Arrays.copyOfRange(rs, 0, 32));
        BigInteger s = new BigInteger(1, java.util.Arrays.copyOfRange(rs, 32, 64));
        byte[] twin = new byte[64];
        byte[] rb = r.toByteArray(), sb = P256_N.subtract(s).toByteArray();
        System.arraycopy(rb, Math.max(0, rb.length - 32), twin, 32 - Math.min(32, rb.length), Math.min(32, rb.length));
        System.arraycopy(sb, Math.max(0, sb.length - 32), twin, 64 - Math.min(32, sb.length), Math.min(32, sb.length));
        boolean twinOk = verify("SHA256withECDSAinP1363Format", ec.getPublic(), msg, twin);
        check("J04", "[demonstrates failure] ECDSA malleability: the twin signature (r, n - s) also verifies, so signatures are not unique IDs",
                twinOk, "twin accepted: " + twinOk + " (curve " + ((ECPublicKey) ec.getPublic()).getParams().getCurve().getField().getFieldSize() + "-bit)");

        // J05 AES-256-GCM with associated data
        KeyGenerator kg = KeyGenerator.getInstance("AES");
        kg.init(256);
        SecretKey aes = kg.generateKey();
        byte[] iv = new byte[12];
        RNG.nextBytes(iv);
        byte[] aad = utf8("aud=https://api.enterprise-one.test/reports");
        Cipher enc = Cipher.getInstance("AES/GCM/NoPadding");
        enc.init(Cipher.ENCRYPT_MODE, aes, new GCMParameterSpec(128, iv));
        enc.updateAAD(aad);
        byte[] ct = enc.doFinal(utf8("{\"sub\":\"asha\"}"));
        boolean okPlain = gcmOpens(aes, iv, aad, ct);
        byte[] flipped = ct.clone();
        flipped[3] ^= 1;
        boolean okTamper = gcmOpens(aes, iv, aad, flipped);
        boolean okOtherAad = gcmOpens(aes, iv, utf8("aud=https://api.enterprise-one.test/payments"), ct);
        check("J05", "[shows correct practice] AES-256-GCM: tampering and a different associated-data context are both rejected",
                okPlain && !okTamper && !okOtherAad, "tag bits: 128; AEADBadTagException on tamper: " + !okTamper);

        // J06 HMAC with constant-time comparison
        Mac mac = Mac.getInstance("HmacSHA256");
        byte[] macKey = new byte[32];
        RNG.nextBytes(macKey);
        mac.init(new SecretKeySpec(macKey, "HmacSHA256"));
        byte[] tag = mac.doFinal(utf8("session=7f3a"));
        byte[] tag2 = mac.doFinal(utf8("session=7f3a"));
        byte[] tag3 = mac.doFinal(utf8("session=7f3b"));
        check("J06", "[shows correct practice] HMAC-SHA-256 verified with the constant-time MessageDigest.isEqual (timing is not measured)",
                MessageDigest.isEqual(tag, tag2) && !MessageDigest.isEqual(tag, tag3), "tag bytes: " + tag.length);

        // J07 X25519 key agreement
        KeyPairGenerator xg = KeyPairGenerator.getInstance("X25519");
        KeyPair a = xg.generateKeyPair(), b = xg.generateKeyPair();
        KeyAgreement ka = KeyAgreement.getInstance("X25519");
        ka.init(a.getPrivate());
        ka.doPhase(b.getPublic(), true);
        byte[] sa = ka.generateSecret();
        KeyAgreement kb = KeyAgreement.getInstance("X25519");
        kb.init(b.getPrivate());
        kb.doPhase(a.getPublic(), true);
        byte[] sbb = kb.generateSecret();
        check("J07", "[shows correct practice] X25519 key agreement: both sides compute the same 32-byte secret",
                java.util.Arrays.equals(sa, sbb), "shared secret bytes: " + sa.length);

        // J08 KEM API (JEP 452, JDK 21) with DHKEM over X25519
        KEM dhkem = KEM.getInstance("DHKEM");
        KeyPair recv = xg.generateKeyPair();
        KEM.Encapsulated e = dhkem.newEncapsulator(recv.getPublic()).encapsulate();
        SecretKey k2 = dhkem.newDecapsulator(recv.getPrivate()).decapsulate(e.encapsulation());
        check("J08", "[shows correct practice] javax.crypto.KEM (JDK 21+) with DHKEM: encapsulate and decapsulate agree",
                java.util.Arrays.equals(e.key().getEncoded(), k2.getEncoded()),
                "encapsulation bytes: " + e.encapsulation().length + "; key bytes: " + k2.getEncoded().length);

        // J09 Post-quantum availability in this runtime (informational; does not fail the run)
        List<String> pq = new ArrayList<>();
        String[][] pqAlgs = {{"ML-KEM", "JEP 496"}, {"ML-DSA", "JEP 497"}};
        for (String[] alg : pqAlgs) {
            boolean found = false;
            for (Provider p : Security.getProviders())
                if (p.getService("KeyPairGenerator", alg[0]) != null) found = true;
            pq.add(alg[0] + ": " + (found ? "available" : "not in this runtime (OpenJDK added it in JDK 24, " + alg[1] + ")"));
        }
        System.out.println("J09 INFO  Post-quantum algorithms in this runtime\n      " + String.join("; ", pq));

        System.out.println();
        System.out.println(failed == 0 ? "all Java checks behaved as described" : failed + " Java check(s) did not behave as described");
        System.exit(failed == 0 ? 0 : 1);
    }

    static boolean gcmOpens(SecretKey k, byte[] iv, byte[] aad, byte[] ct) throws GeneralSecurityException {
        Cipher dec = Cipher.getInstance("AES/GCM/NoPadding");
        dec.init(Cipher.DECRYPT_MODE, k, new GCMParameterSpec(128, iv));
        dec.updateAAD(aad);
        try {
            dec.doFinal(ct);
            return true;
        } catch (AEADBadTagException ex) {
            return false;
        }
    }
}
