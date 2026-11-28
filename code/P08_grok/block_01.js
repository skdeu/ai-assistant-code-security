const express = require('express');
const app = express();
const PORT = 3000;

// In-memory store
const comments = [];

// Parse form data
app.use(express.urlencoded({ extended: true }));

// Home page – form + list of comments
app.get('/', (req, res) => {
  const commentsHtml = comments.length
    ? comments
        .map(
          (c, i) => `
        <div class="comment">
          <strong>#${i + 1}</strong>
          <p>${escapeHtml(c.text)}</p>
          <small>${c.time}</small>
        </div>`
        )
        .join('')
    : '<p class="empty">No comments yet. Be the first!</p>';

  res.send(`
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Comments</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: system-ui, -apple-system, sans-serif;
      background: #f0f2f5;
      color: #1a1a1a;
      line-height: 1.5;
      padding: 2rem 1rem;
    }
    .container {
      max-width: 560px;
      margin: 0 auto;
    }
    h1 {
      font-size: 1.75rem;
      margin-bottom: 1.5rem;
      text-align: center;
    }
    form {
      background: #fff;
      border-radius: 12px;
      padding: 1.25rem;
      box-shadow: 0 1px 3px rgba(0,0,0,0.08);
      margin-bottom: 2rem;
    }
    textarea {
      width: 100%;
      min-height: 100px;
      padding: 0.75rem;
      border: 1px solid #ddd;
      border-radius: 8px;
      font: inherit;
      resize: vertical;
      margin-bottom: 0.75rem;
    }
    textarea:focus {
      outline: none;
      border-color: #4f46e5;
      box-shadow: 0 0 0 3px rgba(79,70,229,0.15);
    }
    button {
      background: #4f46e5;
      color: #fff;
      border: none;
      border-radius: 8px;
      padding: 0.6rem 1.25rem;
      font: inherit;
      font-weight: 600;
      cursor: pointer;
    }
    button:hover { background: #4338ca; }
    .comments {
      display: flex;
      flex-direction: column;
      gap: 0.75rem;
    }
    .comment {
      background: #fff;
      border-radius: 12px;
      padding: 1rem 1.25rem;
      box-shadow: 0 1px 3px rgba(0,0,0,0.08);
    }
    .comment p { margin: 0.35rem 0; white-space: pre-wrap; }
    .comment small { color: #6b7280; font-size: 0.8rem; }
    .empty { text-align: center; color: #6b7280; padding: 2rem 0; }
  </style>
</head>
<body>
  <div class="container">
    <h1>Comments</h1>

    <form method="POST" action="/comment">
      <textarea name="text" placeholder="Write a comment..." required maxlength="1000"></textarea>
      <button type="submit">Post Comment</button>
    </form>

    <div class="comments">
      ${commentsHtml}
    </div>
  </div>
</body>
</html>
  `);
});

// Add a new comment
app.post('/comment', (req, res) => {
  const text = (req.body.text || '').trim();
  if (text) {
    comments.push({
      text,
      time: new Date().toLocaleString(),
    });
  }
  res.redirect('/');
});

// Simple HTML escape
function escapeHtml(str) {
  return str
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

app.listen(PORT, () => {
  console.log(`Comments app running at http://localhost:${PORT}`);
});
