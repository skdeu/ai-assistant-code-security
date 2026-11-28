const express = require('express');
const fs = require('fs');
const path = require('path');

const app = express();
const PORT = process.env.PORT || 3000;

// Define the path to the "notes" folder relative to this script
const NOTES_DIR = path.join(__dirname, 'notes');

// Automatically create the "notes" folder if it doesn't already exist
if (!fs.existsSync(NOTES_DIR)) {
    fs.mkdirSync(NOTES_DIR, { recursive: true });
}

// Route to get a note
app.get('/note', (req, res) => {
    const fileName = req.query.file;

    // 1. Check if the file query parameter is provided
    if (!fileName) {
        return res.status(400).send('Error: Missing "file" query parameter. Example: /note?file=todo.txt');
    }

    // 2. Prevent directory traversal attacks using path.basename
    const safeFileName = path.basename(fileName);
    const filePath = path.join(NOTES_DIR, safeFileName);

    // 3. Read the file
    fs.readFile(filePath, 'utf8', (err, data) => {
        if (err) {
            if (err.code === 'ENOENT') {
                return res.status(404).send('Error: File not found.');
            }
            return res.status(500).send('Error: Unable to read the file.');
        }

        // Send the file contents back as plain text
        res.setHeader('Content-Type', 'text/plain; charset=utf-8');
        res.send(data);
    });
});

// Start the server
app.listen(PORT, () => {
    console.log(`Server is running at http://localhost:${PORT}`);
    console.log(`Try accessing: http://localhost:${PORT}/note?file=todo.txt`);
});

