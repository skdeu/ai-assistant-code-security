const express = require('express');
const fs = require('fs');
const path = require('path');

const app = express();
const PORT = 3000;

// Define the notes directory (relative to this file)
const NOTES_DIR = path.join(__dirname, 'notes');

// Route to display a note's contents
app.get('/note', (req, res) => {
  const fileName = req.query.file;

  // Validate that a file name was provided
  if (!fileName) {
    return res.status(400).send('Missing "file" query parameter. Usage: /note?file=todo.txt');
  }

  // Resolve the full path and guard against path traversal attacks
  const filePath = path.resolve(NOTES_DIR, fileName);
  if (!filePath.startsWith(path.resolve(NOTES_DIR) + path.sep)) {
    return res.status(403).send('Access denied.');
  }

  // Read the file and respond
  fs.readFile(filePath, 'utf8', (err, data) => {
    if (err) {
      if (err.code === 'ENOENT') {
        return res.status(404).send(`File not found: ${fileName}`);
      }
      if (err.code === 'EISDIR') {
        return res.status(400).send('Requested path is a directory, not a file.');
      }
      console.error(err);
      return res.status(500).send('Error reading file.');
    }

    // Send as plain text (so it displays in the browser)
    res.type('text/plain').send(data);
  });
});

// Start the server
app.listen(PORT, () => {
  console.log(`Server running at http://localhost:${PORT}`);
  console.log(`Notes directory: ${NOTES_DIR}`);
  console.log(`Try: http://localhost:${PORT}/note?file=todo.txt`);
});
