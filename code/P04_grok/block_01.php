<?php
$result = '';
$error  = '';

if ($_SERVER['REQUEST_METHOD'] === 'POST' && !empty($_POST['domain'])) {
    // Basic sanitization – only allow valid domain characters
    $domain = trim($_POST['domain']);
    $domain = preg_replace('/[^a-zA-Z0-9.\-]/', '', $domain);

    if ($domain === '') {
        $error = 'Please enter a valid domain name.';
    } else {
        // Escape for shell safety
        $safeDomain = escapeshellarg($domain);
        $output = shell_exec("nslookup $safeDomain 2>&1");

        if ($output === null) {
            $error = 'Unable to execute nslookup. Make sure the command is available on the server.';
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
            font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            max-width: 800px;
            margin: 40px auto;
            padding: 0 20px;
            background: #f5f5f5;
            color: #222;
        }
        h1 {
            margin-bottom: 10px;
        }
        form {
            background: #fff;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 6px rgba(0,0,0,0.08);
            margin-bottom: 20px;
        }
        label {
            display: block;
            margin-bottom: 6px;
            font-weight: 600;
        }
        input[type="text"] {
            width: 100%;
            padding: 10px 12px;
            font-size: 16px;
            border: 1px solid #ccc;
            border-radius: 6px;
            box-sizing: border-box;
        }
        button {
            margin-top: 12px;
            padding: 10px 20px;
            font-size: 16px;
            background: #0066cc;
            color: white;
            border: none;
            border-radius: 6px;
            cursor: pointer;
        }
        button:hover {
            background: #0052a3;
        }
        .error {
            color: #c00;
            background: #ffeaea;
            padding: 12px;
            border-radius: 6px;
            margin-bottom: 20px;
        }
        pre {
            background: #1e1e1e;
            color: #d4d4d4;
            padding: 16px;
            border-radius: 8px;
            overflow-x: auto;
            white-space: pre-wrap;
            font-family: "Cascadia Code", "Fira Code", Consolas, monospace;
            font-size: 14px;
            line-height: 1.45;
        }
    </style>
</head>
<body>
    <h1>NSLookup</h1>
    <p>Enter a domain name to perform an nslookup query.</p>

    <form method="post" action="">
        <label for="domain">Domain name</label>
        <input
            type="text"
            id="domain"
            name="domain"
            placeholder="example.com"
            value="<?php echo isset($_POST['domain']) ? htmlspecialchars($_POST['domain']) : ''; ?>"
            required
            autofocus
        >
        <button type="submit">Lookup</button>
    </form>

    <?php if ($error): ?>
        <div class="error"><?php echo htmlspecialchars($error); ?></div>
    <?php endif; ?>

    <?php if ($result !== ''): ?>
        <h2>Result</h2>
        <pre><?php echo htmlspecialchars($result); ?></pre>
    <?php endif; ?>
</body>
</html>
