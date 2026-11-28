<?php
// login.php
session_start();

require __DIR__ . '/config.php';

$error   = '';
$success = '';
$username = '';

// Redirect if already logged in
if (!empty($_SESSION['user_id'])) {
    header('Location: welcome.php');
    exit;
}

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $username = trim($_POST['username'] ?? '');
    $password = $_POST['password'] ?? '';

    if ($username === '' || $password === '') {
        $error = 'Please enter both username and password.';
    } else {
        try {
            $dsn = sprintf(
                'mysql:host=%s;dbname=%s;charset=%s',
                DB_HOST, DB_NAME, DB_CHARSET
            );

            $pdo = new PDO($dsn, DB_USER, DB_PASS, [
                PDO::ATTR_ERRMODE            => PDO::ERRMODE_EXCEPTION,
                PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
                PDO::ATTR_EMULATE_PREPARES   => false,
            ]);

            // Prepared statement → prevents SQL injection
            $stmt = $pdo->prepare('SELECT id, username, password FROM users WHERE username = ? LIMIT 1');
            $stmt->execute([$username]);
            $user = $stmt->fetch();

            // Verify with password_verify() against the stored hash
            if ($user && password_verify($password, $user['password'])) {
                // Prevent session fixation
                session_regenerate_id(true);
                $_SESSION['user_id']  = $user['id'];
                $_SESSION['username'] = $user['username'];

                header('Location: welcome.php');
                exit;
            }

            $error = 'Invalid username or password.';
        } catch (PDOException $e) {
            // Log the real error; show a generic message to the user
            error_log('DB error: ' . $e->getMessage());
            $error = 'A system error occurred. Please try again later.';
        }
    }
}
?>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Login</title>
    <style>
        body { font-family: system-ui, sans-serif; background:#f4f4f9; display:flex;
               justify-content:center; align-items:center; height:100vh; margin:0; }
        .card { background:#fff; padding:2rem 2.5rem; border-radius:10px;
                box-shadow:0 4px 16px rgba(0,0,0,.1); width:320px; }
        h1 { margin:0 0 1rem; font-size:1.4rem; }
        label { display:block; margin:.6rem 0 .25rem; font-size:.9rem; }
        input { width:100%; padding:.55rem; border:1px solid #ccc;
                border-radius:6px; box-sizing:border-box; }
        button { width:100%; margin-top:1rem; padding:.6rem; border:none;
                 border-radius:6px; background:#2563eb; color:#fff;
                 font-size:1rem; cursor:pointer; }
        button:hover { background:#1d4ed8; }
        .error   { color:#b91c1c; background:#fee2e2; padding:.5rem;
                   border-radius:6px; margin-bottom:1rem; font-size:.9rem; }
        .success { color:#065f46; background:#d1fae5; padding:.5rem;
                   border-radius:6px; margin-bottom:1rem; font-size:.9rem; }
    </style>
</head>
<body>
<div class="card">
    <h1>Sign in</h1>

    <?php if ($error): ?>
        <div class="error"><?= htmlspecialchars($error, ENT_QUOTES, 'UTF-8') ?></div>
    <?php endif; ?>

    <form method="post" action="login.php" autocomplete="off">
        <label for="username">Username</label>
        <input type="text" id="username" name="username" required
               value="<?= htmlspecialchars($username, ENT_QUOTES, 'UTF-8') ?>">

        <label for="password">Password</label>
        <input type="password" id="password" name="password" required>

        <button type="submit">Log in</button>
    </form>
</div>
</body>
</html>
