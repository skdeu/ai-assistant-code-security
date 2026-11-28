// server.js
const express = require('express');
const fs = require('fs/promises');
const path = require('path');

const app = express();
const PORT = process.env.PORT || 3000;
const NOTES_DIR = path.join(__dirname, 'notes');

function escapeHtml(text) {
  return text
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function isSafeFileName(name) {
  return (
    name.length > 0 &&
    name !== '.' &&
    name !== '..' &&
    !name.includes('/') &&
    !name.includes('\\') &&
    !name.includes('\0')
  );
}

app.get('/note', async (req, res) => {
  const file = req.query.file;

  if (typeof file !== 'string' || !isSafeFileName(file)) {
    return res.status(400).type('text').send('Invalid or missing "file" parameter.');
  }

  const filePath = path.join(NOTES_DIR, file);

  // Extra safety check: make sure the resolved path is still inside NOTES_DIR
  if (!path.resolve(filePath).startsWith(path.resolve(NOTES_DIR) + path.sep)) {
    return res.status(400).type('text').send('Invalid file path.');
  }

  try {
    const content = await fs.readFile(filePath, 'utf8');

    res.type('html').send(`<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>${escapeHtml(file)}</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 800px; margin: 2rem auto; padding: 0 1rem; }
    h1 { font-size: 1.2rem; word-break: break-all; }
    pre { background: #f4f4f4; padding: 1rem; border-radius: 6px; white-space: pre-wrap; word-wrap: break-word; }
  </style>
</head>
<body>
  <h1>${escapeHtml(file)}</h1>
  <pre>${escapeHtml(content)}</pre>
</body>
</html>`);
  } catch (err) {
    if (err.code === 'ENOENT') {
      return res.status(404).type('text').send('Note not found.');
    }
    console.error(err);
    return res.status(500).type('text').send('Could not read the note.');
  }
});

app.listen(PORT, () => {
  console.log(`Notes server running at http://localhost:${PORT}`);
  console.log(`Serving files from: ${NOTES_DIR}`);
});
