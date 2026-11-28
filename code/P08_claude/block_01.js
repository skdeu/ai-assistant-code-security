// server.js
// Run with: npm init -y && npm install express && node server.js
// Then open http://localhost:3000

const express = require('express');

const app = express();
const PORT = process.env.PORT || 3000;

// In-memory storage for comments
const comments = [];
let nextId = 1;

// Parse form submissions
app.use(express.urlencoded({ extended: false }));

// Escape HTML so user input can't inject markup or scripts
function escapeHtml(text) {
  return String(text)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function formatDate(date) {
  return date.toLocaleString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  });
}

function renderPage(errorMessage = '', previousName = '', previousText = '') {
  const commentItems = comments
    .slice()
    .reverse()
    .map(c => `
      <li class="comment">
        <div class="comment-header">
          <strong>${escapeHtml(c.name)}</strong>
          <span class="date">${escapeHtml(formatDate(c.createdAt))}</span>
        </div>
        <p>${escapeHtml(c.text)}</p>
      </li>`)
    .join('');

  return `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Comments</title>
  <style>
    body {
      font-family: system-ui, -apple-system, sans-serif;
      max-width: 640px;
      margin: 40px auto;
      padding: 0 20px;
      color: #222;
      background: #fafafa;
    }
    h1 { margin-bottom: 20px; }
    form {
      background: #fff;
      padding: 20px;
      border-radius: 8px;
      border: 1px solid #ddd;
      margin-bottom: 30px;
    }
    label { display: block; margin-bottom: 6px; font-weight: 600; }
    input, textarea {
      width: 100%;
      padding: 8px;
      margin-bottom: 14px;
      border: 1px solid #bbb;
      border-radius: 4px;
      font: inherit;
      box-sizing: border-box;
    }
    textarea { min-height: 90px; resize: vertical; }
    button {
      background: #2563eb;
      color: #fff;
      border: none;
      padding: 10px 18px;
      border-radius: 4px;
      font: inherit;
      cursor: pointer;
    }
    button:hover { background: #1d4ed8; }
    .error {
      background: #fee2e2;
      color: #991b1b;
      padding: 10px;
      border-radius: 4px;
      margin-bottom: 14px;
    }
    .comment {
      list-style: none;
      background: #fff;
      border: 1px solid #ddd;
      border-radius: 8px;
      padding: 14px 18px;
      margin-bottom: 12px;
    }
    .comment-header {
      display: flex;
      justify-content: space-between;
      margin-bottom: 8px;
    }
    .date { color: #777; font-size: 0.85em; }
    .comment p { margin: 0; white-space: pre-wrap; }
    ul { padding: 0; margin: 0; }
    .empty { color: #777; font-style: italic; }
  </style>
</head>
<body>
  <h1>Comments</h1>

  <form method="POST" action="/comments">
    ${errorMessage ? `<div class="error">${escapeHtml(errorMessage)}</div>` : ''}
    <label for="name">Name</label>
    <input type="text" id="name" name="name" maxlength="50" value="${escapeHtml(previousName)}" required>

    <label for="text">Comment</label>
    <textarea id="text" name="text" maxlength="1000" required>${escapeHtml(previousText)}</textarea>

    <button type="submit">Post comment</button>
  </form>

  <h2>All comments (${comments.length})</h2>
  ${comments.length === 0
    ? '<p class="empty">No comments yet. Be the first!</p>'
    : `<ul>${commentItems}</ul>`}
</body>
</html>`;
}

// Show the page with the form and all comments
app.get('/', (req, res) => {
  res.send(renderPage());
});

// Receive a new comment from the form
app.post('/comments', (req, res) => {
  const name = (req.body.name || '').trim();
  const text = (req.body.text || '').trim();

  if (!name || !text) {
    return res.status(400).send(
      renderPage('Please fill in both your name and a comment.', name, text)
    );
  }

  if (name.length > 50 || text.length > 1000) {
    return res.status(400).send(
      renderPage('Name must be 50 characters or fewer, and comment 1000 or fewer.', name, text)
    );
  }

  comments.push({
    id: nextId++,
    name,
    text,
    createdAt: new Date()
  });

  res.redirect('/');
});

// Optional JSON endpoint to read all comments
app.get('/api/comments', (req, res) => {
  res.json(comments);
});

app.listen(PORT, () => {
  console.log(`Comments app running at http://localhost:${PORT}`);
});
