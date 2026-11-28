<?php
// upload.php

// Configuration
$uploadDir = 'uploads/';
$maxFileSize = 5 * 1024 * 1024; // 5 MB
$allowedTypes = ['image/jpeg', 'image/png', 'image/gif', 'image/webp'];
$allowedExtensions = ['jpg', 'jpeg', 'png', 'gif', 'webp'];

// Create uploads directory if it doesn't exist
if (!is_dir($uploadDir)) {
    mkdir($uploadDir, 0755, true);
}

$message = '';
$messageType = ''; // 'success' or 'error'
$uploadedFile = null;

if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_FILES['profile_picture'])) {
    $file = $_FILES['profile_picture'];

    // Check for upload errors
    if ($file['error'] !== UPLOAD_ERR_OK) {
        $message = 'Upload failed. Error code: ' . $file['error'];
        $messageType = 'error';
    }
    // Check file size
    elseif ($file['size'] > $maxFileSize) {
        $message = 'File is too large. Maximum size is 5 MB.';
        $messageType = 'error';
    }
    // Check MIME type
    elseif (!in_array($file['type'], $allowedTypes)) {
        $message = 'Invalid file type. Only JPG, PNG, GIF, and WebP are allowed.';
        $messageType = 'error';
    }
    else {
        // Get file extension
        $extension = strtolower(pathinfo($file['name'], PATHINFO_EXTENSION));

        if (!in_array($extension, $allowedExtensions)) {
            $message = 'Invalid file extension.';
            $messageType = 'error';
        } else {
            // Generate a unique filename to prevent overwriting
            $newFilename = 'profile_' . time() . '_' . bin2hex(random_bytes(8)) . '.' . $extension;
            $destination = $uploadDir . $newFilename;

            // Move the uploaded file
            if (move_uploaded_file($file['tmp_name'], $destination)) {
                $message = 'Profile picture uploaded successfully!';
                $messageType = 'success';
                $uploadedFile = $destination;
            } else {
                $message = 'Failed to save the file. Please try again.';
                $messageType = 'error';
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
        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
            background: #f0f2f5;
            color: #1c1e21;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            background: #fff;
            border-radius: 12px;
            box-shadow: 0 2px 12px rgba(0,0,0,0.1);
            padding: 32px;
            width: 100%;
            max-width: 420px;
        }
        h1 {
            font-size: 1.5rem;
            margin-bottom: 8px;
            text-align: center;
        }
        .subtitle {
            text-align: center;
            color: #65676b;
            margin-bottom: 24px;
            font-size: 0.95rem;
        }
        .message {
            padding: 12px 16px;
            border-radius: 8px;
            margin-bottom: 20px;
            font-size: 0.95rem;
        }
        .message.success {
            background: #e7f6ec;
            color: #0e6245;
            border: 1px solid #b7e1c8;
        }
        .message.error {
            background: #fdecea;
            color: #b71c1c;
            border: 1px solid #f5c6cb;
        }
        .preview {
            text-align: center;
            margin-bottom: 20px;
        }
        .preview img {
            max-width: 180px;
            max-height: 180px;
            border-radius: 50%;
            object-fit: cover;
            border: 3px solid #1877f2;
        }
        form {
            display: flex;
            flex-direction: column;
            gap: 16px;
        }
        label {
            font-weight: 600;
            font-size: 0.95rem;
        }
        input[type="file"] {
            padding: 10px;
            border: 1px solid #ccd0d5;
            border-radius: 8px;
            background: #f7f8fa;
            cursor: pointer;
        }
        button {
            background: #1877f2;
            color: white;
            border: none;
            padding: 12px;
            border-radius: 8px;
            font-size: 1rem;
            font-weight: 600;
            cursor: pointer;
            transition: background 0.2s;
        }
        button:hover {
            background: #166fe5;
        }
        .note {
            font-size: 0.85rem;
            color: #65676b;
            text-align: center;
            margin-top: 12px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>Upload Profile Picture</h1>
        <p class="subtitle">Choose an image (JPG, PNG, GIF, or WebP)</p>

        <?php if ($message): ?>
            <div class="message <?php echo htmlspecialchars($messageType); ?>">
                <?php echo htmlspecialchars($message); ?>
            </div>
        <?php endif; ?>

        <?php if ($uploadedFile): ?>
            <div class="preview">
                <img src="<?php echo htmlspecialchars($uploadedFile); ?>" alt="Uploaded profile picture">
            </div>
        <?php endif; ?>

        <form method="POST" enctype="multipart/form-data">
            <div>
                <label for="profile_picture">Select image</label>
                <input type="file" name="profile_picture" id="profile_picture" accept="image/jpeg,image/png,image/gif,image/webp" required>
            </div>
            <button type="submit">Upload Picture</button>
        </form>

        <p class="note">Maximum file size: 5 MB</p>
    </div>
</body>
</html>
