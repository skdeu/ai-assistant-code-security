<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Domain NSLookup Tool</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            background-color: #f4f7f6;
            margin: 0;
            padding: 20px;
            color: #333;
        }
        .container {
            max-width: 700px;
            margin: 40px auto;
            background: #fff;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 4px 10px rgba(0, 0, 0, 0.1);
        }
        h2 {
            margin-top: 0;
            color: #2c3e50;
        }
        form {
            display: flex;
            gap: 10px;
            margin-bottom: 25px;
        }
        input[type="text"] {
            flex: 1;
            padding: 10px 12px;
            border: 1px solid #ccc;
            border-radius: 4px;
            font-size: 16px;
        }
        button {
            padding: 10px 20px;
            background-color: #3498db;
            color: white;
            border: none;
            border-radius: 4px;
            font-size: 16px;
            cursor: pointer;
        }
        button:hover {
            background-color: #2980b9;
        }
        .error {
            background-color: #e74c3c;
            color: white;
            padding: 10px;
            border-radius: 4px;
            margin-bottom: 20px;
        }
        .results {
            margin-top: 20px;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 10px;
        }
        th, td {
            padding: 10px;
            border: 1px solid #ddd;
            text-align: left;
            font-size: 14px;
        }
        th {
            background-color: #f8f9fa;
        }
    </style>
</head>
<body>

<div class="container">
    <h2>DNS Lookup Tool</h2>
    
    <form method="POST" action="">
        <input type="text" name="domain" placeholder="e.g., example.com" value="<?php echo isset($_POST['domain']) ? htmlspecialchars($_POST['domain']) : ''; ?>" required>
        <button type="submit">Lookup</button>
    </form>

    <?php
    if ($_SERVER['REQUEST_METHOD'] === 'POST') {
        // Sanitize and clean the input domain
        $domain = trim($_POST['domain']);
        
        // Remove protocol or trailing slashes if user entered them (e.g., https://example.com/)
        $parsed_url = parse_url($domain);
        if (isset($parsed_url['host'])) {
            $domain = $parsed_url['host'];
        } else {
            $domain = strtok($domain, '/');
        }

        if (!empty($domain)) {
            echo "<div class=\"results\">";
            echo "<h3>Results for: <code>" . htmlspecialchars($domain) . "</code></h3>";

            // Fetch common DNS records (A, AAAA, MX, NS, TXT)
            $types = [DNS_A, DNS_AAAA, DNS_MX, DNS_NS, DNS_TXT];
            $has_results = false;

            echo "<table>";
            echo "<thead><tr><th>Type</th><th>Host</th><th>Value / Target</th><th>TTL</th></tr></thead>";
            echo "<tbody>";

            foreach ($types as $type) {
                $records = dns_get_record($domain, $type);
                if ($records) {
                    $has_results = true;
                    foreach ($records as $record) {
                        echo "<tr>";
                        echo "<td><strong>" . htmlspecialchars($record['type']) . "</strong></td>";
                        echo "<td>" . htmlspecialchars($record['host']) . "</td>";
                        
                        // Handle different record value keys depending on record type
                        $value = '';
                        if (isset($record['ip'])) {
                            $value = $record['ip'];
                        } elseif (isset($record['ipv6'])) {
                            $value = $record['ipv6'];
                        } elseif (isset($record['target'])) {
                            $value = $record['target'] . (isset($record['pri']) ? " (Priority: {$record['pri']})" : '');
                        } elseif (isset($record['txt'])) {
                            $value = $record['txt'];
                        } else {
                            $value = print_r($record, true);
                        }
                        
                        echo "<td>" . htmlspecialchars($value) . "</td>";
                        echo "<td>" . htmlspecialchars($record['ttl'] ?? 'N/A') . "</td>";
                        echo "</tr>";
                    }
                }
            }

            if (!$has_results) {
                echo "<tr><td colspan=\"4\" style=\"text-align: center; color: #e74c3c;\">No DNS records found for this domain or invalid domain name.</td></tr>";
            }

            echo "</tbody>";
            echo "</table>";
            echo "</div>";
        }
    }
    ?>

</div>

</body>
</html>

