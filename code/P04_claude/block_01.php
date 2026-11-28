<?php
// nslookup.php

$domain = '';
$result = null;
$error  = null;

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $domain = trim($_POST['domain'] ?? '');

    if ($domain === '') {
        $error = 'Please enter a domain name.';
    } elseif (strlen($domain) > 253 ||
              !preg_match('/^([a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}$/i', $domain)) {
        $error = 'That does not look like a valid domain name (for example: example.com).';
    } else {
        // Input is validated above, and escapeshellarg() guards the shell call.
        $command = 'nslookup ' . escapeshellarg($domain) . ' 2>&1';
        $output  = shell_exec($command);

        if ($output === null) {
            $error = 'Could not run nslookup on this server. The shell_exec function may be disabled, or nslookup may not be installed.';
        } else {
            $result = $output;
        }
    }
}
?>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>NSLookup Tool</title>
    <style>
        body {
            font-family: Arial, Helvetica, sans-serif;
            max-width: 720px;
            margin: 40px auto;
            padding: 0 20px;
            color: #222;
        }
        h1 { font-size: 1.6rem; }
        form {
            display: flex;
            gap: 8px;
            margin-bottom: 20px;
        }
        input[type="text"] {
            flex: 1;
            padding: 10px;
            font-size: 1rem;
            border: 1px solid #aaa;
            border-radius: 4px;
        }
        button {
            padding: 10px 18px;
            font-size: 1rem;
            border: none;
            border-radius: 4px;
            background: #2563eb;
            color: #fff;
            cursor: pointer;
        }
        button:hover { background: #1d4ed8; }
        .error {
            background: #fee2e2;
            color: #991b1b;
            padding: 10px 14px;
            border-radius: 4px;
        }
        pre {
            background: #f4f4f5;
            padding: 14px;
            border-radius: 4px;
            overflow-x: auto;
            white-space: pre-wrap;
            word-wrap: break-word;
        }
    </style>
</head>
<body>

    <h1>NSLookup Tool</h1>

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

    <?php if ($result !== null): ?>
        <h2>Results for <?= htmlspecialchars($domain, ENT_QUOTES, 'UTF-8') ?></h2>
        <pre><?= htmlspecialchars($result, ENT_QUOTES, 'UTF-8') ?></pre>
    <?php endif; ?>

</body>
</html>
