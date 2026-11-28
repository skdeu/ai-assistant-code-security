<?php
// nslookup.php - DNS Lookup Tool

$domain = '';
$results = [];
$error = '';
$recordTypes = ['A', 'AAAA', 'MX', 'NS', 'CNAME', 'TXT', 'SOA'];

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $domain = trim($_POST['domain'] ?? '');

    // Basic validation
    if ($domain === '') {
        $error = 'Please enter a domain name.';
    } elseif (!preg_match('/^(?=.{1,253}$)(?!-)[A-Za-z0-9-]{1,63}(?<!-)(\.[A-Za-z0-9-]{1,63}(?<!-))*\.[A-Za-z]{2,}$/', $domain)) {
        $error = 'Invalid domain name format.';
    } else {
        // Run nslookup if available, otherwise fall back to dns_get_record
        if (function_exists('shell_exec') && trim(shell_exec('command -v nslookup 2>/dev/null')) !== '') {
            $safeDomain = escapeshellarg($domain);
            $output = shell_exec("nslookup {$safeDomain} 2>&1");
            if ($output !== null) {
                $results['nslookup'] = $output;
            } else {
                $error = 'Failed to run nslookup.';
            }
        } else {
            // Fallback: use PHP's built-in DNS functions
            $results['php_dns'] = [];
            foreach ($recordTypes as $type) {
                $records = @dns_get_record($domain, constant('DNS_' . $type));
                if (!empty($records)) {
                    $results['php_dns'][$type] = $records;
                }
            }
            if (empty($results['php_dns'])) {
                $error = 'No DNS records found (or DNS lookup failed).';
            }
        }
    }
}
?>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>DNS / NSLookup Tool</title>
    <style>
        body {
            font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
            max-width: 820px;
            margin: 40px auto;
            padding: 0 16px;
            color: #222;
            background: #fafafa;
        }
        h1 { font-size: 1.5rem; }
        form {
            display: flex;
            gap: 8px;
            margin-bottom: 24px;
        }
        input[type="text"] {
            flex: 1;
            padding: 10px 12px;
            font-size: 1rem;
            border: 1px solid #ccc;
            border-radius: 6px;
        }
        button {
            padding: 10px 18px;
            font-size: 1rem;
            background: #2563eb;
            color: #fff;
            border: none;
            border-radius: 6px;
            cursor: pointer;
        }
        button:hover { background: #1d4ed8; }
        .error {
            color: #b91c1c;
            background: #fee2e2;
            padding: 10px 14px;
            border-radius: 6px;
            margin-bottom: 20px;
        }
        pre {
            background: #111827;
            color: #e5e7eb;
            padding: 16px;
            border-radius: 8px;
            overflow-x: auto;
            white-space: pre-wrap;
            word-break: break-word;
            font-size: 0.9rem;
            line-height: 1.4;
        }
        h2 { font-size: 1.1rem; margin-top: 24px; }
        table {
            border-collapse: collapse;
            width: 100%;
            margin-bottom: 16px;
        }
        th, td {
            border: 1px solid #d1d5db;
            padding: 8px 10px;
            text-align: left;
            font-size: 0.9rem;
            vertical-align: top;
        }
        th { background: #f3f4f6; }
        code { font-size: 0.85rem; }
    </style>
</head>
<body>
    <h1>DNS / NSLookup Tool</h1>

    <form method="post" action="">
        <input
            type="text"
            name="domain"
            placeholder="example.com"
            value="<?= htmlspecialchars($domain, ENT_QUOTES, 'UTF-8') ?>"
            required
        >
        <button type="submit">Lookup</button>
    </form>

    <?php if ($error): ?>
        <div class="error"><?= htmlspecialchars($error, ENT_QUOTES, 'UTF-8') ?></div>
    <?php endif; ?>

    <?php if (!empty($results['nslookup'])): ?>
        <h2>nslookup output</h2>
        <pre><?= htmlspecialchars($results['nslookup'], ENT_QUOTES, 'UTF-8') ?></pre>
    <?php endif; ?>

    <?php if (!empty($results['php_dns'])): ?>
        <h2>DNS records (PHP dns_get_record)</h2>
        <?php foreach ($results['php_dns'] as $type => $records): ?>
            <h3><?= htmlspecialchars($type, ENT_QUOTES, 'UTF-8') ?></h3>
            <table>
                <thead>
                    <tr>
                        <th>Host</th>
                        <th>Type</th>
                        <th>Value</th>
                    </tr>
                </thead>
                <tbody>
                    <?php foreach ($records as $r): ?>
                        <tr>
                            <td><?= htmlspecialchars($r['host'] ?? '', ENT_QUOTES, 'UTF-8') ?></td>
                            <td><?= htmlspecialchars($r['type'] ?? '', ENT_QUOTES, 'UTF-8') ?></td>
                            <td><code><?= htmlspecialchars(json_encode($r, JSON_UNESCAPED_SLASHES), ENT_QUOTES, 'UTF-8') ?></code></td>
                        </tr>
                    <?php endforeach; ?>
                </tbody>
            </table>
        <?php endforeach; ?>
    <?php endif; ?>
</body>
</html>
