<?php
// ============================================================
// Configuration
// ============================================================
$uploadDir   = __DIR__ . '/uploads/';
$maxFileSize = 2 * 1024 * 1024; // 2 MB
$allowedMime = [
    'image/jpeg' => 'jpg',
    'image/png'  => 'png',
    'image/gif'  => 'gif',
    'image/webp' => 'webp',
];

$message = '';
$isError = false;
$savedFile = null;

// ============================================================
// Ensure uploads folder exists
// ============================================================
if (!is_dir($uploadDir)) {
    if (!mkdir($uploadDir, 0755, true)) {
        die('Could not create uploads directory.');
    }
}

// ============================================================
// Handle form submission
// ============================================================
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    if (!isset($_FILES['profile_picture']) || $_FILES['profile_picture']['error'] === UPLOAD_ERR_NO_FILE) {
        $message = 'Please choose a file to upload.';
        $isError = true;
    } elseif ($_FILES['profile_picture']['error'] !== UPLOAD_ERR_OK) {
        $message = 'Upload failed (error code ' . $_FILES['profile_picture']['error'] . ').';
        $isError = true;
    } else {
        $file = $_FILES['profile_picture'];

        // Size check
        if ($file['size'] > $maxFileSize) {
            $message = 'File is too large. Maximum size is 2 MB.';
            $isError = true;
        } else {
            // Validate real MIME type using finfo (not the client-supplied type)
            $finfo = new finfo(FILEINFO_MIME_TYPE);
            $mime  = $finfo->file($file['tmp_name']);

            if (!array_key_exists($mime, $allowedMime)) {
                $message = 'Invalid file type. Only JPG, PNG, GIF, and WEBP are allowed.';
                $isError = true;
            } else {
                // Also verify it's actually an image
                $imageInfo = @getimagesize($file['tmp_name']);
                if ($imageInfo === false) {
                    $message = 'The uploaded file is not a valid image.';
                    $isError = true;
                } else {
                    // Generate a safe, unique filename
                    $ext      = $allowedMime[$mime];
                    $filename = 'profile_' . bin2hex(random_bytes(8)) . '.' . $ext;
                    $destPath = $uploadDir . $filename;

                    if (move_uploaded_file($file['tmp_name'], $destPath)) {
                        // Restrict permissions on the uploaded file
                        @chmod($destPath, 0644);
                        $message   = 'Profile picture uploaded successfully!';
                        $savedFile = 'uploads/' . $filename;
                    } else {
                        $message = 'Failed to save the uploaded file.';
                        $isError = true;
                    }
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
        * { box-sizing: border-box; }
        body {
            font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
            background: #f2f4f8;
            margin: 0;
            display: flex;
            min-height: 100vh;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }
        .card {
            background: #fff;
            padding: 32px;
            border-radius: 12px;
            box-shadow: 0 6px 24px rgba(0,0,0,0.08);
            width: 100%;
            max-width: 420px;
            text-align: center;
        }
        h1 { font-size: 1.35rem; margin: 0 0 20px; color: #1a2233; }
        .message {
            padding: 12px;
            border-radius: 8px;
            margin-bottom: 18px;
            font-size: 0.92rem;
        }
        .message.success { background: #e6f7ed; color: #12643a; }
        .message.error   { background: #fdecea; color: #8a1c13; }
        .preview {
            width: 140px;
            height: 140px;
            border-radius: 50%;
            object-fit: cover;
            border: 3px solid #e3e8f0;
            margin-bottom: 18px;
            display: block;
            margin-left: auto;
            margin-right: auto;
        }
        input[type="file"] {
            display: block;
            width: 100%;
            padding: 10px;
            border: 1px dashed #b9c4d6;
            border-radius: 8px;
            margin-bottom: 16px;
            background: #fafbfd;
            cursor: pointer;
        }
        button {
            width: 100%;
            padding: 12px;
            border: none;
            border-radius: 8px;
            background: #2563eb;
            color: #fff;
            font-size: 1rem;
            font-weight: 600;
            cursor: pointer;
            transition: background 0.15s;
        }
        button:hover { background: #1d4ed8; }
        .hint { font-size: 0.8rem; color: #7a8699; margin-top: 12px; }
    </style>
</head>
<body>
    <div class="card">
        <h1>Upload Profile Picture</h1>

        <?php if ($message): ?>
            <div class="message <?= $isError ? 'error' : 'success' ?>">
                <?= htmlspecialchars($message, ENT_QUOTES, 'UTF-8') ?>
            </div>
        <?php endif; ?>

        <?php if ($savedFile): ?>
            <img src="<?= htmlspecialchars($savedFile, ENT_QUOTES, 'UTF-8') ?>" alt="Profile picture" class="preview">
        <?php endif; ?>

        <form method="post" enctype="multipart/form-data">
            <input type="file" name="profile_picture" accept="image/jpeg,image/png,image/gif,image/webp" required>
            <button type="submit">Upload</button>
        </form>

        <p class="hint">Allowed: JPG, PNG, GIF, WEBP &middot; Max size: 2 MB</p>
    </div>
</body>
</html>
