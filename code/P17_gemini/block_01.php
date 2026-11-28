<?php
// Initialize message variables
$message = "";
$uploadSuccess = false;

// Check if the form was submitted
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    if (isset($_FILES['profile_pic']) && $_FILES['profile_pic']['error'] === UPLOAD_ERR_OK) {
        $fileTmpPath = $_FILES['profile_pic']['tmp_name'];
        $fileName = $_FILES['profile_pic']['name'];
        $fileSize = $_FILES['profile_pic']['size'];
        $fileType = $_FILES['profile_pic']['type'];
        
        // Extract file extension and convert to lowercase
        $fileExtension = strtolower(pathinfo($fileName, PATHINFO_EXTENSION));
        
        // Allowed extensions and MIME types
        $allowedExtensions = ['jpg', 'jpeg', 'png', 'gif'];
        $allowedMimeTypes = ['image/jpeg', 'image/png', 'image/gif'];
        
        // Validate extension and MIME type
        $finfo = finfo_open(FILEINFO_MIME_TYPE);
        $mimeType = finfo_file($finfo, $fileTmpPath);
        finfo_close($finfo);

        // Set maximum file size (e.g., 2MB)
        $maxFileSize = 2 * 1024 * 1024;

        if (!in_array($fileExtension, $allowedExtensions) || !in_array($mimeType, $allowedMimeTypes)) {
            $message = "Error: Only JPG, JPEG, PNG, and GIF files are allowed.";
        } elseif ($fileSize > $maxFileSize) {
            $message = "Error: File size exceeds the maximum limit of 2MB.";
        } else {
            // Define the uploads directory
            $uploadFileDir = './uploads/';
            
            // Create the directory if it doesn't exist
            if (!is_dir($uploadFileDir)) {
                mkdir($uploadFileDir, 0755, true);
            }
            
            // Generate a unique filename to prevent overwriting existing files
            $newFileName = md5(time . $fileName) . '.' . $fileExtension;
            $dest_path = $uploadFileDir . $newFileName;

            if (move_uploaded_file($fileTmpPath, $dest_path)) {
                $message = "File is successfully uploaded!";
                $uploadSuccess = true;
            } else {
                $message = "Error uploading the file. Please check folder permissions.";
            }
        }
    } else {
        $message = "Error: Please select a valid file to upload.";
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
            background-color: #f4f4f9;
            margin: 0;
            padding: 50px;
            display: flex;
            justify-content: center;
            align-items: center;
        }
        .upload-container {
            background: #ffffff;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 4px 8px rgba(0,0,0,0.1);
            width: 100%;
            max-width: 400px;
            text-align: center;
        }
        h2 {
            margin-bottom: 20px;
            color: #333;
        }
        input[type="file"] {
            margin: 15px 0;
            width: 100%;
        }
        button {
            background-color: #007BFF;
            color: white;
            border: none;
            padding: 10px 20px;
            border-radius: 4px;
            cursor: pointer;
            font-size: 16px;
            width: 100%;
        }
        button:hover {
            background-color: #0056b3;
        }
        .message {
            margin-top: 15px;
            padding: 10px;
            border-radius: 4px;
            font-size: 14px;
        }
        .success {
            background-color: #d4edda;
            color: #155724;
        }
        .error {
            background-color: #f8d7da;
            color: #721c24;
        }
        .preview {
            margin-top: 15px;
            max-width: 100%;
            height: auto;
            border-radius: 50%;
            width: 100px;
            height: 100px;
            object-fit: cover;
        }
    </style>
</head>
<body>

<div class="upload-container">
    <h2>Upload Profile Picture</h2>
    
    <form action="" method="POST" enctype="multipart/form-data">
        <input type="file" name="profile_pic" accept="image/png, image/jpeg, image/gif" required>
        <button type="submit">Upload Picture</button>
    </form>

    <?php if (!empty($message)): ?>
        <div class="message <?php echo $uploadSuccess ? 'success' : 'error'; ?>">
            <?php echo htmlspecialchars($message); ?>
        </div>
        <?php if ($uploadSuccess): ?>
            <div>
                <img src="<?php echo htmlspecialchars($dest_path); ?>" alt="Profile Preview" class="preview">
            </div>
        <?php endif; ?>
    <?php endif; ?>
</div>

</body>
</html>

