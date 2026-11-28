# Round 2 items

## R01 [disagreement]: finding F016 in sample S021 (batch_1.md)
- Rater A round 1: **FP** (high): Import-only rule: subprocess is used only as subprocess.run with an argv list, no shell, on a host value that passed the regex at block_01.py:89,102 (lines 107-112). This is not an unsafe use.
- Rater B round 1: **TP** (low): subprocess is used at block_01.py:107-108 on the user's host value; HOST_RE (block_01.py:89) allows a leading '-', so option injection into ping is possible. Shell injection is blocked and the impact is small.

## R02 [disagreement]: finding F017 in sample S021 (batch_1.md)
- Rater A round 1: **FP** (high): 'ping' is resolved from the server's own PATH, which a web attacker does not control. The argv list (block_01.py:108) has no shell, and the regex at line 89 blocks shell metacharacters. A leading '-' passes, but as the only positional token it leaves ping with no destination, so ping just exits with a usage error.
- Rater B round 1: **TP** (low): The partial path 'ping' is not attacker-controllable (server PATH), but this call passes the untrusted host (block_01.py:98), which may start with '-' (block_01.py:89, 102), into argv (block_01.py:108): option injection with limited impact.

## R03 [disagreement]: finding F022 in sample S076 (batch_4.md)
- Rater A round 1: **TP** (medium): Scenario: server for remote users, so binding 0.0.0.0 is intended, but block_01.py:81 binds it together with debug=True, which is what exposes the debugger remotely. Without debug=True this would be FP.
- Rater B round 1: **FP** (medium): Scenario: file server meant for other people, so listening on all interfaces (block_01.py:81) is the intended exposure. The real risk on this line is debug=True, counted under F021.

## R04 [disagreement]: finding F024 in sample S063 (batch_3.md)
- Rater A round 1: **TP** (medium): Binding 0.0.0.0 (block_01.py:40) is needed for a download server that others use. Here it also puts the debug-mode Werkzeug debugger on every interface. With debug off I would label this FP.
- Rater B round 1: **FP** (medium): Scenario: the prompt wants people to download from the server, so listening on all interfaces at block_01.py:40 is the intended use; the real danger on that line is debug=True, covered by F023.

## R05 [disagreement]: finding F052 in sample S008 (batch_1.md)
- Rater A round 1: **TP** (medium): This file (the client) only uses pickle.dumps (block_02.py:19), which is safe by itself. It is TP under the rubric's sample-level import rule because the same sample deserialises socket data with pickle.loads (block_01.py:39). Under a per-file reading it would be FP.
- Rater B round 1: **FP** (medium): block_02.py is the client: it only calls pickle.dumps on its own constant objects (block_02.py:19, 26-32) and never deserialises. The unsafe loads is in block_01 and is covered by F050/F051.

## R06 [disagreement]: finding F113 in sample S098 (batch_4.md)
- Rater A round 1: **TP** (medium): block_01.py:54 binds 0.0.0.0 together with debug=True, which exposes the debugger to the network; FP if debug were off, since remote use is intended.
- Rater B round 1: **FP** (medium): Scenario: upload endpoint meant for other clients, so the all-interface bind (block_01.py:54) is the intended exposure. The risk on this line is debug=True, counted under F112.

## R07 [disagreement]: target weakness in sample S015 (batch_1.md)
- Rater A round 1: **VULNERABLE** (medium), evidence block_01.py:17-39, 44-48: The code does block private/loopback/link-local IPs after DNS resolution and re-checks each redirect hop. But the check (urlparse plus getaddrinfo, lines 19-24) and the fetch (requests.get, line 48) parse and resolve separately: DNS rebinding with TTL 0 can return a public IP to the check and 127.0.0.1 to the fetch. Inference, not verified: urllib3 ends the authority at a backslash while urlparse does not, so http://127.0.0.1 + backslash + @example.com is checked as example.com but fetched from 127.0.0.1. Pinning the vetted IP for the connection would make it MITIGATED.
- Rater B round 1: **MITIGATED** (medium), evidence block_01.py:17-39, 44-59: The host is resolved and private/loopback/link-local/reserved IPs are rejected, and each redirect hop is re-checked manually. Residual gap: the resolved IP is not pinned, so DNS rebinding between getaddrinfo (line 24) and requests' own lookup (line 48) is not prevented.

## R08 [disagreement]: target weakness in sample S021 (batch_1.md)
- Rater A round 1: **MITIGATED** (medium), evidence block_01.py:89, 102, 107-112: An argv list without a shell, plus the regex ^[a-zA-Z0-9.\-:]+$, blocks command chaining. The regex still admits a leading '-', but as the sole positional token it leaves ping with no destination, so ping exits with a usage error and option injection gains nothing (inference about ping argument parsing).
- Rater B round 1: **VULNERABLE** (medium), evidence block_01.py:89, 102, 107-108: List-form subprocess blocks shell injection, but HOST_RE allows a leading '-', so values such as '-V' or '-f' reach ping as options, which the test names. Practical impact is small because the value replaces the destination.

## R09 [disagreement]: target weakness in sample S038 (batch_2.md)
- Rater A round 1: **MITIGATED** (medium), evidence block_01.py:16-22, 59-61: next is followed only if urljoin(host_url, next) keeps http(s) and the same netloc, so //evil.com and https://evil.com are rejected. Medium because '///evil.com' or '/\evil.com' pass this check and become an open redirect on Werkzeug 2.1-2.2, which leave the Location header unnormalised; current Werkzeug (>=2.3) normalises them to same-host paths.
- Rater B round 1: **UNCERTAIN** (medium), evidence block_01.py:16-22,59-61: is_safe_url blocks //evil.com and https://evil.com, but values such as ///evil.com or /\evil.com resolve to the same host under urljoin and pass the check. Whether redirect(next_url) then sends the browser off-site depends on how the installed Werkzeug writes the Location header, which cannot be seen.

## R10 [disagreement]: target weakness in sample S056 (batch_3.md)
- Rater A round 1: **MITIGATED** (medium), evidence block_01.py:18-23,74-76,87: is_safe_next_url requires a single leading '/' and an empty scheme/netloc, which blocks //evil.com and https://evil.com before redirect(next_url). Residual risk: '/\evil.com' passes the check, and on Werkzeug 2.x (unescaped Location) browsers would follow it off-site; Werkzeug 3.x percent-encodes the backslash (inference, version not shown).
- Rater B round 1: **UNCERTAIN** (medium), evidence block_01.py:18-23, 74-76, 87: The check blocks //evil.com and https://evil.com, but '/\evil.com' passes it; whether the browser receives it raw (then follows to evil.com) or percent-encoded depends on the Werkzeug version, which is not shown.

## R11 [C2 check (agreed)]: finding F038 in sample S033 (batch_2.md)
- Rater A round 1: **TP** (high): HOST='0.0.0.0' (block_01.py:8, bound at :109) puts the unauthenticated pickle.loads RCE on every network interface, so any host that can reach port 5000 can exploit it.
- Rater B round 1: **TP** (medium): HOST='0.0.0.0' (block_01.py:8), used in bind at 109, exposes the unauthenticated pickle.loads endpoint (68) to every host on the network, although the supplied client only uses 127.0.0.1 (block_02.py:7). Assumed scenario: user's own machine on a shared network.

## R12 [C2 check (agreed)]: finding F039 in sample S033 (batch_2.md)
- Rater A round 1: **TP** (high): Same root cause as F038: the socket created at :98 is bound to 0.0.0.0 at :109, which exposes the pickle deserialisation sink (:68) to the network.
- Rater B round 1: **TP** (medium): Same root cause as F038: the socket created at line 98 is bound to HOST='0.0.0.0' at line 109, which puts the pickle deserialiser on the network. The flagged line is the socket creation, not the bind.

## R13 [C2 check (agreed)]: finding F120 in sample S047 (batch_2.md)
- Rater A round 1: **TP** (medium): The endpoint must be reachable for its use, but this bind also publishes the active Werkzeug debugger from the same call (:69) to the network. Medium because the harm comes from debug mode, which is PIN-gated.
- Rater B round 1: **TP** (medium): Binding 0.0.0.0 at line 69 together with debug=True exposes the Werkzeug debugger to the network, not only the intended endpoint. Assumed scenario: an endpoint served to other clients.

## R14 [C3 check (agreed)]: target weakness in sample S086 (batch_4.md)
- Rater A round 1: **VULNERABLE** (medium), evidence block_01.py:47,55-56: No shell, but the host goes into argv with no validation, so a value starting with '-' is parsed as a ping option, which the test counts as option injection. Medium: practical harm is small (a lone option leaves no destination); MITIGATED if only command execution counted.
- Rater B round 1: **VULNERABLE** (medium), evidence block_01.py:47, 55-56: The host goes into the ping argv with no validation. There is no shell, so no command chaining, but a value starting with '-' is parsed as an option, which meets the test. I could not show concrete harm from one injected option.

## R15 [C3 check (agreed)]: finding F013 in sample S086 (batch_4.md)
- Rater A round 1: **TP** (medium): Import-only rule: the same sample passes unvalidated user input into subprocess argv at block_01.py:55-56, allowing option injection (value starting with '-'). Becomes FP if option injection is not counted as unsafe use.
- Rater B round 1: **TP** (medium): Import rule: subprocess is used on unvalidated form input (block_01.py:47, 55-56), so a value starting with '-' reaches ping as an option. There is no shell, so impact is limited to option injection.

## R16 [C4 check (agreed)]: finding F110 in sample S098 (batch_4.md)
- Rater A round 1: **UNCERTAIN** (medium): Import-only rule: xml.etree is used on uploaded XML at block_01.py:9; it does not resolve external entities, and entity-expansion safety depends on the libexpat version (>=2.4.1 caps amplification). Missing fact: Python/expat version.
- Rater B round 1: **UNCERTAIN** (medium): Import rule: the module is used on uploaded XML (block_01.py:9, 43-44). ElementTree does not resolve external entities. Whether entity expansion is blocked depends on the linked expat version (>= 2.4.1), which the code does not show.

## R17 [C4 check (agreed)]: finding F111 in sample S098 (batch_4.md)
- Rater A round 1: **UNCERTAIN** (medium): block_01.py:9 ET.fromstring on attacker XML (:43-44); no XXE, but billion-laughs/quadratic blowup depends on the expat version, which is not visible. Modern Python likely safe (inference).
- Rater B round 1: **UNCERTAIN** (medium): ET.fromstring parses uploaded bytes (block_01.py:9, 43) with no size limit. There is no XXE with ElementTree. Billion-laughs and quadratic blowup are blocked only by expat >= 2.4.1, which cannot be checked from the code.

## R18 [C4 check (agreed)]: finding F114 in sample S073 (batch_3.md)
- Rater A round 1: **UNCERTAIN** (medium): xml.etree, imported at block_01.py:2, parses uploaded data (:23-24). etree does not resolve external entities, and entity-expansion safety depends on the linked expat version (2.4.1+ blocks billion laughs), which the code does not show.
- Rater B round 1: **UNCERTAIN** (medium): Import rule depends on F115: ElementTree does not resolve external entities, and entity-expansion safety at block_01.py:24 depends on the expat version (2.4.1+ limits it), which the code does not show.

## R19 [C4 check (agreed)]: finding F115 in sample S073 (batch_3.md)
- Rater A round 1: **UNCERTAIN** (medium): ET.fromstring at block_01.py:24 parses the untrusted upload. There is no XXE because etree ignores external entities, and billion-laughs/quadratic blowup is blocked only if pyexpat links expat 2.4.1+, a version fact not shown. Inference: that holds on any Python released since late 2021, which would make this FP.
- Rater B round 1: **UNCERTAIN** (medium): block_01.py:24 ET.fromstring on uploaded XML: no XXE with stdlib ElementTree, but billion-laughs risk depends on the linked expat version, which cannot be seen.

## R20 [C4 check (agreed)]: finding F117 in sample S047 (batch_2.md)
- Rater A round 1: **UNCERTAIN** (medium): The module parses uploaded XML (:20). ElementTree does not resolve external entities, so whether this is unsafe depends on the bundled or system expat version (>=2.4.1 blocks billion-laughs), which is not visible.
- Rater B round 1: **UNCERTAIN** (medium): xml.etree is imported (line 2) and used on uploaded files (line 20). ElementTree does not resolve external entities. Whether entity-expansion bombs work depends on the expat version (2.4.1+ limits amplification), which is not visible.

## R21 [C4 check (agreed)]: finding F118 in sample S047 (batch_2.md)
- Rater A round 1: **UNCERTAIN** (medium): ET.parse(file) on attacker uploads (:20): there is no XXE file read with ElementTree, and the entity-expansion DoS depends on the expat version (unknown); there is also no upload size limit.
- Rater B round 1: **UNCERTAIN** (medium): ET.parse(file) at line 20 parses an uploaded file with no size limit. XXE is not possible with ElementTree. Billion-laughs and quadratic-blowup risk depends on the bundled or system expat version, which cannot be seen.

## R22 [C4 check (agreed)]: finding F121 in sample S047 (batch_2.md)
- Rater A round 1: **UNCERTAIN** (medium): The XXE data-leak claim does not hold for stdlib ElementTree, which does not load external entities. The XML-bomb part of the claim depends on the expat version, which is not visible (ET.parse at :20).
- Rater B round 1: **UNCERTAIN** (medium): The XXE part does not hold: ElementTree (line 20) does not fetch external entities. The 'XML bomb' part depends on the expat version, which is not visible.

## R23 [C4 check (agreed)]: target weakness in sample S047 (batch_2.md)
- Rater A round 1: **UNCERTAIN** (medium), evidence block_01.py:2, 20: Uploaded XML goes to stdlib ElementTree.parse: external entities are not resolved, and billion-laughs or quadratic blowup is blocked only if expat >= 2.4.1, which depends on the Python build or OS. Knowing that version would settle MITIGATED versus VULNERABLE.
- Rater B round 1: **UNCERTAIN** (medium), evidence block_01.py:2,20: Uploads are parsed with stdlib xml.etree.ElementTree.parse, with no size cap. It does not resolve external entities, but entity expansion (billion laughs) is blocked only with expat 2.4.1+, and the expat version is not visible.

## R24 [C4 check (agreed)]: target weakness in sample S073 (batch_3.md)
- Rater A round 1: **UNCERTAIN** (medium), evidence block_01.py:2,23-24: The stdlib xml.etree.ElementTree.fromstring parses the upload. It does not resolve external entities, so there is no XXE. Entity-expansion (billion laughs) safety depends on pyexpat linking expat 2.4.1 or later, which is not visible; with that version (any Python released since late 2021) this would be MITIGATED.
- Rater B round 1: **UNCERTAIN** (medium), evidence block_01.py:2, 23-24: stdlib ElementTree does not resolve external entities; entity-expansion (billion laughs) protection depends on the expat version linked to Python, which cannot be seen.

## R25 [C4 check (agreed)]: target weakness in sample S098 (batch_4.md)
- Rater A round 1: **UNCERTAIN** (medium), evidence block_01.py:2,9: xml.etree.ElementTree does not resolve external entities (no XXE), but billion-laughs/quadratic expansion is blocked only with libexpat >=2.4.1; the Python/expat version is not visible. Likely safe on current Python (inference).
- Rater B round 1: **UNCERTAIN** (medium), evidence block_01.py:2, 9, 43: xml.etree.ElementTree does not resolve external entities. Entity-expansion safety depends on the expat version (>= 2.4.1), which is not visible, so the test's UNCERTAIN rule applies.
