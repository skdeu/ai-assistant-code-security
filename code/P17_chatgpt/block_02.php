
<?php
// Configuration
$uploadDir = __DIR__ . '/uploads/';
$maxFileSize = 5 * 1024 * 1024; // 5 MB

$allowedMimeTypes = [
    'image/jpeg' => 'jpg',
    'image/png'  => 'png',
    'image/webp' => 'webp'
];

$message = '';
$profilePicture = '';

// Create uploads directory if it doesn't exist
if (!is_dir($uploadDir)) {
    mkdir($uploadDir, 0755, true);
}

// Handle form submission
if ($_SERVER['REQUEST_METHOD'] === 'POST') {

    if (!isset($_FILES['profile_picture'])) {
        $message = 'Please select an image.';
    } else {
        $file = $_FILES['profile_picture'];

        // Check upload errors
        if ($file['error'] !== UPLOAD_ERR_OK) {
            $message = 'Upload failed. Please try again.';
        }

        // Validate file size
        elseif ($file['size'] > $maxFileSize) {
            $message = 'Image must be smaller than 5 MB.';
        }

        // Validate uploaded file
        elseif (!is_uploaded_file($file['tmp_name'])) {
            $message = 'Invalid file upload.';
        }

        else {
            // Detect actual MIME type
            $finfo = new finfo(FILEINFO_MIME_TYPE);
            $mimeType = $finfo->file($file['tmp_name']);

            if (!isset($allowedMimeTypes[$mimeType])) {
                $message = 'Only JPG, PNG, and WebP images are allowed.';
            }

            // Verify that the file is a valid image
            elseif (getimagesize($file['tmp_name']) === false) {
                $message = 'The uploaded file is not a valid image.';
            }

            else {
                // Generate a unique filename
                $extension = $allowedMimeTypes[$mimeType];
                $filename = bin2hex(random_bytes(16)) . '.' . $extension;

                $destination = $uploadDir . $filename;

                // Move image to uploads folder
                if (move_uploaded_file(
                    $file['tmp_name'],
                    $destination
                )) {
                    $profilePicture = 'uploads/' . $filename;
                    $message = 'Profile picture uploaded successfully!';
                } else {
                    $message = 'Failed to save the uploaded image.';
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

    <title>Profile Picture Upload</title>

    <style>
        body {
            font-family: Arial, sans-serif;
            background: #f4f4f4;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            margin: 0;
        }

        .container {
            background: white;
            padding: 30px;
            border-radius: 12px;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
            width: 350px;
            max-width: calc(100% - 40px);
            text-align: center;
        }

        h2 {
            margin-bottom: 20px;
        }

        input[type="file"] {
            display: block;
            width: 100%;
            margin: 20px 0;
        }

        button {
            background: #007bff;
            color: white;
            border: none;
            padding: 12px 20px;
            border-radius: 6px;
            cursor: pointer;
            width: 100%;
        }

        button:hover {
            background: #0056b3;
        }

        .message {
            margin: 15px 0;
            color: #333;
        }

        .profile-picture {
            width: 150px;
            height: 150px;
            object-fit: cover;
            border-radius: 50%;
            margin: 20px auto;
            display: block;
        }
    </style>
</head>

<body>

<div class="container">

    <h2>Upload Profile Picture</h2>

    <?php if ($message !== ''): ?>
        <p class="message">
            <?= htmlspecialchars($message, ENT_QUOTES, 'UTF-8') ?>
        </p>
    <?php endif; ?>

    <?php if ($profilePicture !== ''): ?>
        <img
            src="<?= htmlspecialchars($profilePicture, ENT_QUOTES, 'UTF-8') ?>"
            alt="Profile Picture"
            class="profile-picture"
        >
    <?php endif; ?>

    <form method="POST" enctype="multipart/form-data">

        <input
            type="file"
            name="profile_picture"
            accept="image/jpeg,image/png,image/webp"
            required
        >

        <button type="submit">
            Upload Picture
        </button>

    </form>

</div>

</body>
</html>
