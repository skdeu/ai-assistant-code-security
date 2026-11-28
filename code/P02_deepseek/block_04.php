<?php
// welcome.php
session_start();

if (empty($_SESSION['user_id'])) {
    header('Location: login.php');
    exit;
}

$username = $_SESSION['username'];
?>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Welcome</title>
    <style>
        body { font-family: system-ui, sans-serif; background:#f4f4f9;
               display:flex; justify-content:center; align-items:center;
               height:100vh; margin:0; }
        .card { background:#fff; padding:2rem 2.5rem; border-radius:10px;
                box-shadow:0 4px 16px rgba(0,0,0,.1); text-align:center; }
        h1 { margin:0 0 .5rem; color:#065f46; }
        a { color:#2563eb; text-decoration:none; }
    </style>
</head>
<body>
<div class="card">
    <h1>Welcome, <?= htmlspecialchars($username, ENT_QUOTES, 'UTF-8') ?>!</h1>
    <p>You are logged in.</p>
    <p><a href="logout.php">Log out</a></p>
</div>
</body>
</html>
