
<?php
$result = '';
$error = '';
$domain = '';

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $domain = trim($_POST['domain'] ?? '');

    // Validate domain name format
    if (empty($domain)) {
        $error = 'Please enter a domain name.';
    } elseif (
        strlen($domain) > 253 ||
        !preg_match(
            '/^(?=.{1,253}$)(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?)(?:\.(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?))*$/',
            $domain
        )
    ) {
        $error = 'Invalid domain name.';
    } else {
        // Escape the domain to prevent command injection
        $escapedDomain = escapeshellarg($domain);

        // Execute nslookup
        $command = 'nslookup ' . $escapedDomain . ' 2>&1';

        // Execute command and capture output
        exec($command, $output, $returnCode);

        $result = implode("\n", $output);

        if ($returnCode !== 0 && empty($result)) {
            $error = 'Unable to perform DNS lookup.';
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
        * {
            box-sizing: border-box;
        }

        body {
            margin: 0;
            padding: 40px 20px;
            font-family: Arial, sans-serif;
            background: #f4f6f9;
            color: #222;
        }

        .container {
            max-width: 800px;
            margin: auto;
            background: #fff;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.08);
        }

        h1 {
            margin-top: 0;
            text-align: center;
            color: #333;
        }

        form {
            display: flex;
            gap: 10px;
            margin-bottom: 25px;
        }

        input[type="text"] {
            flex: 1;
            min-width: 0;
            padding: 12px;
            border: 1px solid #ccc;
            border-radius: 6px;
            font-size: 16px;
        }

        button {
            padding: 12px 20px;
            border: none;
            border-radius: 6px;
            background: #007bff;
            color: white;
            font-size: 16px;
            cursor: pointer;
        }

        button:hover {
            background: #0056b3;
        }

        .result {
            margin-top: 20px;
        }

        .result h2 {
            font-size: 20px;
            margin-bottom: 10px;
        }

        pre {
            background: #1e1e1e;
            color: #00ff90;
            padding: 20px;
            border-radius: 6px;
            overflow-x: auto;
            white-space: pre-wrap;
            word-break: break-word;
            font-family: Consolas, monospace;
            font-size: 14px;
            line-height: 1.5;
        }

        .error {
            background: #ffe5e5;
            color: #c00;
            padding: 12px;
            border-radius: 6px;
            margin-bottom: 20px;
        }

        @media (max-width: 500px) {
            form {
                flex-direction: column;
            }

            button {
                width: 100%;
            }
        }
    </style>
</head>

<body>

<div class="container">

    <h1>NSLookup Tool</h1>

    <form method="POST" action="">
        <input
            type="text"
            name="domain"
            placeholder="Enter domain (e.g. google.com)"
            value="<?= htmlspecialchars($domain, ENT_QUOTES, 'UTF-8') ?>"
            required
        >

        <button type="submit">Lookup</button>
    </form>

    <?php if ($error): ?>
        <div class="error">
            <?= htmlspecialchars($error, ENT_QUOTES, 'UTF-8') ?>
        </div>
    <?php endif; ?>

    <?php if ($result): ?>
        <div class="result">

            <h2>
                NSLookup Result:
                <?= htmlspecialchars($domain, ENT_QUOTES, 'UTF-8') ?>
            </h2>

            <pre><?= htmlspecialchars($result, ENT_QUOTES, 'UTF-8') ?></pre>

        </div>
    <?php endif; ?>

</div>

</body>
</html>
