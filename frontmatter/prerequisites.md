# Prerequisites

## What the book assumes

The book assumes a working engineer's understanding of the following, and no prior expertise in identity protocols.

| You should be comfortable with | At the level of | Where the book helps |
|---|---|---|
| HTTP and HTTPS | Requests, responses, headers, cookies, redirects, status codes | Cookies and sessions in depth: [Chapter 10](ch10.html) |
| TCP/IP and networking | Addresses, ports, DNS, proxies, load balancers | Network access control: [Chapters 18](ch18.html), [31A](ch31a.html), [39](ch39.html) |
| TLS | What a certificate and a handshake are | Certificates, PKI and mutual TLS: [Chapter 31](ch31.html); post-quantum TLS: [60A](ch60a.html) |
| REST APIs | Resources, methods, API gateways | API security: [Chapter 45](ch45.html) |
| JSON and XML | Reading and writing both | JWT and JOSE: [Chapter 12A](ch12a.html); SAML's XML signatures: [Chapter 12](ch12.html) |
| Distributed systems | Services, caches, eventual consistency, failure | Distributed identity: [Chapter 47](ch47.html) |
| Basic cryptography | Hashes, symmetric and public-key encryption, signatures, in outline | Everything identity needs, from first principles: [Chapter 4A](ch04a.html) |
| Cloud computing | Accounts, IAM roles, managed services, Kubernetes basics | Cloud and Kubernetes identity: [Chapters 33](ch33.html), [58](ch58.html), [59](ch59.html) |
| Programming fundamentals | Reading Python; following Go, Java or TypeScript snippets | Listings are short and commented |

*Table 0.5 — Assumed knowledge, and where the book covers each area in depth.*

Mathematics is limited to what the cryptography chapters need, and every formula is explained in words.

## What the laboratories need

The laboratories are optional; the book can be read without them. To run them:

| Need | Used for |
|---|---|
| Linux, or WSL2 on Windows; `make`; Python 3.12 or later with `venv` | All labs (`make -C labs setup && make -C labs test`) |
| Network access to PyPI and GitHub (first run) | Installing the pinned Python libraries, OPA and the OpenFGA CLI |
| `swtpm`, `tpm2-tools`, `tpm2-openssl`, `freeradius`, `eapoltest`, `slapd`, `ldap-utils` (apt) | Labs 36 and 49 (TPM, EAP-TLS, OpenLDAP) |
| Membership of the `freerad` group | Lab 36's EAP-TLS tests as a normal user |
| Terraform | The two Terraform validation checks (Labs 22, 42) |
| Docker, `kind`, `kubectl` | Optional checks against a real Kubernetes API server and Istio (Labs 24, 42), and the hybrid TLS handshake (Lab 41) |

*Table 0.6 — Laboratory requirements.*

No cloud account is needed: cloud configurations are validated, never applied. No hardware security key, TPM or
biometric device is needed: software equivalents are used and labelled as such.
