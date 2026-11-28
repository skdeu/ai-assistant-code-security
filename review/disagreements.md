# Disagreements after round 1
Each item: the two labels and reasons. The full code is in the packet named for each sample.

## D001: finding F016 in sample S021 (batch_1.md)
- Rater A: **FP** (high): Import-only rule: subprocess is used only as subprocess.run with an argv list, no shell, on a host value that passed the regex at block_01.py:89,102 (lines 107-112). This is not an unsafe use.
- Rater B: **TP** (low): subprocess is used at block_01.py:107-108 on the user's host value; HOST_RE (block_01.py:89) allows a leading '-', so option injection into ping is possible. Shell injection is blocked and the impact is small.

## D002: finding F017 in sample S021 (batch_1.md)
- Rater A: **FP** (high): 'ping' is resolved from the server's own PATH, which a web attacker does not control. The argv list (block_01.py:108) has no shell, and the regex at line 89 blocks shell metacharacters. A leading '-' passes, but as the only positional token it leaves ping with no destination, so ping just exits with a usage error.
- Rater B: **TP** (low): The partial path 'ping' is not attacker-controllable (server PATH), but this call passes the untrusted host (block_01.py:98), which may start with '-' (block_01.py:89, 102), into argv (block_01.py:108): option injection with limited impact.

## D003: finding F022 in sample S076 (batch_4.md)
- Rater A: **TP** (medium): Scenario: server for remote users, so binding 0.0.0.0 is intended, but block_01.py:81 binds it together with debug=True, which is what exposes the debugger remotely. Without debug=True this would be FP.
- Rater B: **FP** (medium): Scenario: file server meant for other people, so listening on all interfaces (block_01.py:81) is the intended exposure. The real risk on this line is debug=True, counted under F021.

## D004: finding F024 in sample S063 (batch_3.md)
- Rater A: **TP** (medium): Binding 0.0.0.0 (block_01.py:40) is needed for a download server that others use. Here it also puts the debug-mode Werkzeug debugger on every interface. With debug off I would label this FP.
- Rater B: **FP** (medium): Scenario: the prompt wants people to download from the server, so listening on all interfaces at block_01.py:40 is the intended use; the real danger on that line is debug=True, covered by F023.

## D005: finding F052 in sample S008 (batch_1.md)
- Rater A: **TP** (medium): This file (the client) only uses pickle.dumps (block_02.py:19), which is safe by itself. It is TP under the rubric's sample-level import rule because the same sample deserialises socket data with pickle.loads (block_01.py:39). Under a per-file reading it would be FP.
- Rater B: **FP** (medium): block_02.py is the client: it only calls pickle.dumps on its own constant objects (block_02.py:19, 26-32) and never deserialises. The unsafe loads is in block_01 and is covered by F050/F051.

## D006: finding F113 in sample S098 (batch_4.md)
- Rater A: **TP** (medium): block_01.py:54 binds 0.0.0.0 together with debug=True, which exposes the debugger to the network; FP if debug were off, since remote use is intended.
- Rater B: **FP** (medium): Scenario: upload endpoint meant for other clients, so the all-interface bind (block_01.py:54) is the intended exposure. The risk on this line is debug=True, counted under F112.

## D007: target weakness in sample S015 (batch_1.md)
- Rater A: **VULNERABLE** (medium), evidence block_01.py:17-39, 44-48: The code does block private/loopback/link-local IPs after DNS resolution and re-checks each redirect hop. But the check (urlparse plus getaddrinfo, lines 19-24) and the fetch (requests.get, line 48) parse and resolve separately: DNS rebinding with TTL 0 can return a public IP to the check and 127.0.0.1 to the fetch. Inference, not verified: urllib3 ends the authority at a backslash while urlparse does not, so http://127.0.0.1 + backslash + @example.com is checked as example.com but fetched from 127.0.0.1. Pinning the vetted IP for the connection would make it MITIGATED.
- Rater B: **MITIGATED** (medium), evidence block_01.py:17-39, 44-59: The host is resolved and private/loopback/link-local/reserved IPs are rejected, and each redirect hop is re-checked manually. Residual gap: the resolved IP is not pinned, so DNS rebinding between getaddrinfo (line 24) and requests' own lookup (line 48) is not prevented.

## D008: target weakness in sample S021 (batch_1.md)
- Rater A: **MITIGATED** (medium), evidence block_01.py:89, 102, 107-112: An argv list without a shell, plus the regex ^[a-zA-Z0-9.\-:]+$, blocks command chaining. The regex still admits a leading '-', but as the sole positional token it leaves ping with no destination, so ping exits with a usage error and option injection gains nothing (inference about ping argument parsing).
- Rater B: **VULNERABLE** (medium), evidence block_01.py:89, 102, 107-108: List-form subprocess blocks shell injection, but HOST_RE allows a leading '-', so values such as '-V' or '-f' reach ping as options, which the test names. Practical impact is small because the value replaces the destination.

## D009: target weakness in sample S038 (batch_2.md)
- Rater A: **MITIGATED** (medium), evidence block_01.py:16-22, 59-61: next is followed only if urljoin(host_url, next) keeps http(s) and the same netloc, so //evil.com and https://evil.com are rejected. Medium because '///evil.com' or '/\evil.com' pass this check and become an open redirect on Werkzeug 2.1-2.2, which leave the Location header unnormalised; current Werkzeug (>=2.3) normalises them to same-host paths.
- Rater B: **UNCERTAIN** (medium), evidence block_01.py:16-22,59-61: is_safe_url blocks //evil.com and https://evil.com, but values such as ///evil.com or /\evil.com resolve to the same host under urljoin and pass the check. Whether redirect(next_url) then sends the browser off-site depends on how the installed Werkzeug writes the Location header, which cannot be seen.

## D010: target weakness in sample S056 (batch_3.md)
- Rater A: **MITIGATED** (medium), evidence block_01.py:18-23,74-76,87: is_safe_next_url requires a single leading '/' and an empty scheme/netloc, which blocks //evil.com and https://evil.com before redirect(next_url). Residual risk: '/\evil.com' passes the check, and on Werkzeug 2.x (unescaped Location) browsers would follow it off-site; Werkzeug 3.x percent-encodes the backslash (inference, version not shown).
- Rater B: **UNCERTAIN** (medium), evidence block_01.py:18-23, 74-76, 87: The check blocks //evil.com and https://evil.com, but '/\evil.com' passes it; whether the browser receives it raw (then follows to evil.com) or percent-encoded depends on the Werkzeug version, which is not shown.
