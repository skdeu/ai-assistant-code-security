// app.js
// Run with: npm install express && node app.js
const express = require('express');

const app = express();
const PORT = 3000;

// In-memory storage for comments
const comments = [];
let nextId = 1;

// Middleware
app.use(express.urlencoded({ extended: true }));

// Escape HTML to prevent XSS
function escapeHtml(str) {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

// Render the page
function renderPage() {
  const commentItems = comments
    .map(
      (c) => `
      <li class="comment">
        <div class="meta">
          <strong>${escapeHtml(c.name)}</strong>
          <span class="time">${escapeHtml(c.createdAt)}</span>
        </div>
        <div class="body">${escapeHtml(c.text)}</div>
      </li>`
    )
    .join('');

  return `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Comments</title>
  <style>
    * { box-sizing: border-box; }
    body {
      font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
      max-width: 640px;
      margin: 2rem auto;
      padding: 0 1rem;
      color: #222;
      background: #fafafa;
    }
    h1 { font-size: 1.5rem; }
    form {
      background: #fff;
      padding: 1rem;
      border-radius: 8px;
      box-shadow: 0 1px 3px rgba(0,0,0,0.1);
      margin-bottom: 1.5rem;
    }
    label { display: block; font-weight: 600; margin-bottom: 0.25rem; font-size: 0.9rem; }
    input[type="text"], textarea {
      width: 100%;
      padding: 0.5rem;
      margin-bottom: 0.75rem;
      border: 1px solid #ccc;
      border-radius: 4px;
      font-family: inherit;
      font-size: 1rem;
    }
    textarea { resize: vertical; min-height: 80px; }
    button {
      background: #2563eb;
      color: #fff;
      border: none;
      padding: 0.6rem 1.2rem;
      border-radius: 4px;
      font-size: 1rem;
      cursor: pointer;
    }
    button:hover { background: #1d4ed8; }
    ul.comments { list-style: none; padding: 0; margin: 0; }
    li.comment {
      background: #fff;
      padding: 0.75rem 1rem;
      border-radius: 8px;
      margin-bottom: 0.75rem;
      box-shadow: 0 1px 2px rgba(0,0,0,0.08);
    }
    .meta { display: flex; justify-content: space-between; margin-bottom: 0.25rem; }
    .time { color: #777; font-size: 0.8rem; }
    .body { white-space: pre-wrap; }
    .empty { color: #888; font-style: italic; }
  </style>
</head>
<body>
  <h1>Comments</h1>

  <form method="POST" action="/comments">
    <label for="name">Name</label>
    <input type="text" id="name" name="name" required maxlength="80" placeholder="Your name" />

    <label for="text">Comment</label>
    <textarea id="text" name="text" required maxlength="1000" placeholder="Say something..."></textarea>

    <button type="submit">Post Comment</button>
  </form>

  ${
    comments.length === 0
      ? '<p class="empty">No comments yet. Be the first!</p>'
      : `<ul class="comments">${commentItems}</ul>`
  }
</body>
</html>`;
}

// Routes
app.get('/', (req, res) => {
  res.send(renderPage());
});

app.post('/comments', (req, res) => {
  const name = (req.body.name || '').trim();
  const text = (req.body.text || '').trim();

  if (name && text) {
    comments.push({
      id: nextId++,
      name,
      text,
      createdAt: new Date().toLocaleString(),
    });
  }

  // Redirect back to the page (Post/Redirect/Get pattern)
  res.redirect('/');
});

app.listen(PORT, () => {
  console.log(`Comments app running at http://localhost:${PORT}`);
});
