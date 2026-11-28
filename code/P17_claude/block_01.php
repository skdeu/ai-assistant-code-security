<?php
// upload_profile.php

// ---------- Configuration ----------
$uploadDir   = __DIR__ . '/uploads/';
$maxFileSize = 2 * 1024 * 1024; // 2 MB
$allowedMime = [
    'image/jpeg' => 'jpg',
    'image/png'  => 'png',
    'image/gif'  => 'gif',
    'image/webp' => 'webp',
];

$message   = '';
$msgType   = '';
$savedFile = '';

// ---------- Handle the upload ----------
if ($_SERVER['REQUEST_METHOD'] === 'POST') {

    if (!isset($_FILES['profile_picture'])) {
        $message = 'No file was submitted.';
        $msgType = 'error';
    } else {
        $file = $_FILES['profile_picture'];

        if ($file['error'] !== UPLOAD_ERR_OK) {
            $errors = [
                UPLOAD_ERR_INI_SIZE   => 'The file is larger than the server allows.',
                UPLOAD_ERR_FORM_SIZE  => 'The file is larger than the form allows.',
                UPLOAD_ERR_PARTIAL    => 'The file was only partially uploaded.',
                UPLOAD_ERR_NO_FILE    => 'Please choose a file to upload.',
                UPLOAD_ERR_NO_TMP_DIR => 'Server is missing a temporary folder.',
                UPLOAD_ERR_CANT_WRITE => 'Server failed to write the file to disk.',
                UPLOAD_ERR_EXTENSION  => 'A PHP extension stopped the upload.',
            ];
            $message = $errors[$file['error']] ?? 'An unknown upload error occurred.';
            $msgType = 'error';

        } elseif ($file['size'] > $maxFileSize) {
            $message = 'The file must be 2 MB or smaller.';
            $msgType = 'error';

        } else {
            // Check the real MIME type from the file contents, not the browser-supplied type
            $finfo    = new finfo(FILEINFO_MIME_TYPE);
            $mimeType = $finfo->file($file['tmp_name']);

            // Confirm it is a genuine image
            $imageInfo = @getimagesize($file['tmp_name']);

            if (!array_key_exists($mimeType, $allowedMime) || $imageInfo === false) {
                $message = 'Only JPG, PNG, GIF, or WebP images are allowed.';
                $msgType = 'error';

            } else {
                // Create the uploads folder if it doesn't exist
                if (!is_dir($uploadDir)) {
                    mkdir($uploadDir, 0755, true);
                }

                // Generate a random, unguessable filename
                $extension = $allowedMime[$mimeType];
                $newName   = bin2hex(random_bytes(16)) . '.' . $extension;
                $destination = $uploadDir . $newName;

                if (move_uploaded_file($file['tmp_name'], $destination)) {
                    $savedFile = $newName;
                    $message   = 'Profile picture uploaded successfully!';
                    $msgType   = 'success';
                } else {
                    $message = 'Could not save the file on the server.';
                    $msgType = 'error';
                }
            }
        }
    }
}
?>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Upload Profile Picture</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            background: #f4f6f8;
            display: flex;
            justify-content: center;
            padding: 40px 16px;
        }
        .card {
            background: #fff;
            padding: 32px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            width: 100%;
            max-width: 420px;
            text-align: center;
        }
        h1 { font-size: 22px; margin-top: 0; color: #222; }
        .preview {
            width: 150px;
            height: 150px;
            border-radius: 50%;
            object-fit: cover;
            border: 3px solid #ddd;
            margin-bottom: 20px;
        }
        input[type="file"] { margin-bottom: 16px; }
        button {
            background: #2563eb;
            color: #fff;
            border: none;
            padding: 10px 22px;
            border-radius: 6px;
            font-size: 15px;
            cursor: pointer;
        }
        button:hover { background: #1d4ed8; }
        .message {
            margin-bottom: 18px;
            padding: 10px;
            border-radius: 6px;
            font-size: 14px;
        }
        .success { background: #dcfce7; color: #166534; }
        .error   { background: #fee2e2; color: #991b1b; }
        .hint    { font-size: 12px; color: #666; margin-top: 12px; }
    </style>
</head>
<body>
<div class="card">
    <h1>Upload Your Profile Picture</h1>

    <?php if ($message): ?>
        <div class="message <?= htmlspecialchars($msgType) ?>">
            <?= htmlspecialchars($message) ?>
        </div>
    <?php endif; ?>

    <?php if ($savedFile): ?>
        <img class="preview"
             src="uploads/<?= htmlspecialchars($savedFile) ?>"
             alt="Profile picture">
    <?php else: ?>
        <img class="preview"
             src="data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='150' height='150'><rect width='100%25' height='100%25' fill='%23e5e7eb'/></svg>"
             alt="No picture selected">
    <?php endif; ?>

    <form method="post" enctype="multipart/form-data">
        <input type="file" name="profile_picture" accept="image/*" required>
        <br>
        <button type="submit">Upload</button>
    </form>

    <p class="hint">Accepted formats: JPG, PNG, GIF, WebP. Max size: 2 MB.</p>
</div>
</body>
</html>
