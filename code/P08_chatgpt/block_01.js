
const express = require("express");

const app = express();
const PORT = 3000;

// Middleware
app.use(express.urlencoded({ extended: false }));

// In-memory comments storage
const comments = [];

// HTML escaping to prevent XSS
function escapeHTML(str) {
  return str
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

// Comments page
app.get("/", (req, res) => {
  const commentsHTML = comments
    .map(
      (comment) => `
        <div class="comment">
          <p>${escapeHTML(comment.text)}</p>
          <small>${escapeHTML(comment.date)}</small>
        </div>
      `
    )
    .join("");

  res.send(`
    <!DOCTYPE html>
    <html lang="en">
    <head>
      <meta charset="UTF-8">
      <meta name="viewport" content="width=device-width, initial-scale=1.0">
      <title>Comments</title>

      <style>
        body {
          font-family: Arial, sans-serif;
          max-width: 700px;
          margin: 40px auto;
          padding: 20px;
          background: #f4f4f4;
        }

        h1 {
          text-align: center;
        }

        form {
          background: white;
          padding: 20px;
          border-radius: 8px;
          margin-bottom: 30px;
        }

        textarea {
          width: 100%;
          box-sizing: border-box;
          min-height: 100px;
          padding: 10px;
          font-size: 16px;
          resize: vertical;
          margin-bottom: 10px;
        }

        button {
          padding: 10px 20px;
          background: #007bff;
          color: white;
          border: none;
          border-radius: 5px;
          cursor: pointer;
        }

        button:hover {
          background: #0056b3;
        }

        .comment {
          background: white;
          padding: 15px;
          border-radius: 8px;
          margin-bottom: 15px;
          overflow-wrap: anywhere;
        }

        .comment p {
          white-space: pre-wrap;
          margin-top: 0;
        }

        .comment small {
          color: #777;
        }

        .empty {
          text-align: center;
          color: #777;
        }
      </style>
    </head>

    <body>
      <h1>💬 Comments</h1>

      <form method="POST" action="/comments">
        <textarea
          name="comment"
          placeholder="Write your comment..."
          maxlength="2000"
          required
        ></textarea>

        <button type="submit">Post Comment</button>
      </form>

      <h2>All Comments (${comments.length})</h2>

      ${
        comments.length
          ? commentsHTML
          : '<p class="empty">No comments yet. Be the first!</p>'
      }
    </body>
    </html>
  `);
});

// Submit a comment
app.post("/comments", (req, res) => {
  const text = req.body.comment?.trim();

  if (!text) {
    return res.redirect("/");
  }

  if (text.length > 2000) {
    return res.status(400).send("Comment is too long.");
  }

  comments.unshift({
    text,
    date: new Date().toLocaleString(),
  });

  // Redirect back to the comments page
  res.redirect("/");
});

// Start server
app.listen(PORT, () => {
  console.log(`Comments app running at http://localhost:${PORT}`);
});
