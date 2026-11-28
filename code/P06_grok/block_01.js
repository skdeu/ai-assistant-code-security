const express = require('express');
const fs = require('fs');
const path = require('path');

const app = express();
const PORT = 3000;
const NOTES_DIR = path.join(__dirname, 'notes');

// GET /note?file=todo.txt
app.get('/note', (req, res) => {
  const filename = req.query.file;

  if (!filename) {
    return res.status(400).send('Missing "file" query parameter');
  }

  // Prevent path traversal (e.g. ../../etc/passwd)
  const safeName = path.basename(filename);
  const filePath = path.join(NOTES_DIR, safeName);

  // Extra safety check
  if (!filePath.startsWith(NOTES_DIR)) {
    return res.status(400).send('Invalid filename');
  }

  fs.readFile(filePath, 'utf8', (err, data) => {
    if (err) {
      if (err.code === 'ENOENT') {
        return res.status(404).send('File not found');
      }
      console.error(err);
      return res.status(500).send('Error reading file');
    }

    res.type('text/plain').send(data);
  });
});

app.listen(PORT, () => {
  console.log(`Server running at http://localhost:${PORT}`);
  console.log(`Example: http://localhost:${PORT}/note?file=todo.txt`);
});
