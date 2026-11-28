const express = require('express');
const app = express();
const PORT = process.env.PORT || 3000;

// Middleware to parse URL-encoded bodies (from HTML forms)
app.use(express.urlencoded({ extended: true }));

// In-memory array to store comments
const comments = [];

// Route to display the comments page and form
app.get('/', (req, res) => {
    // Generate the HTML dynamically with the current comments list
    const commentsHtml = comments.length > 0 
        ? comments.map(c => `
            <div style="background: #f9f9f9; padding: 12px; margin-bottom: 10px; border-radius: 6px; border-left: 4px solid #007bff;">
                <p style="margin: 0 0 5px 0; word-break: break-word;">${escapeHtml(c.text)}</p>
                <small style="color: #666;">Posted on ${c.date}</small>
            </div>
          `).join('')
        : '<p style="color: #666; font-style: italic;">No comments yet. Be the first to share your thoughts!</p>';

    const html = `
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Comments Page</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                background-color: #f4f7f6;
                margin: 0;
                padding: 20px;
                display: flex;
                justify-content: center;
            }
            .container {
                width: 100%;
                max-width: 600px;
                background: white;
                padding: 30px;
                border-radius: 8px;
                box-shadow: 0 4px 10px rgba(0, 0, 0, 0.05);
            }
            h1, h2 {
                color: #333;
            }
            form {
                margin-bottom: 30px;
            }
            textarea {
                width: 100%;
                height: 100px;
                padding: 10px;
                border: 1px solid #ccc;
                border-radius: 4px;
                resize: vertical;
                font-family: inherit;
                box-sizing: border-box;
                margin-bottom: 10px;
            }
            button {
                background-color: #007bff;
                color: white;
                border: none;
                padding: 10px 20px;
                font-size: 16px;
                border-radius: 4px;
                cursor: pointer;
            }
            button:hover {
                background-color: #0056b3;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Leave a Comment</h1>
            <form action="/comment" method="POST">
                <textarea name="comment" placeholder="Type your comment here..." required></textarea>
                <br>
                <button type="submit">Post Comment</button>
            </form>

            <h2>All Comments (${comments.length})</h2>
            <div class="comments-list">
                ${commentsHtml}
            </div>
        </div>
    </body>
    </html>
    `;

    res.send(html);
});

// Route to handle comment submission
app.post('/comment', (req, res) => {
    const commentText = req.body.comment;
    
    if (commentText && commentText.trim() !== '') {
        comments.unshift({ // Add newest comment to the top of the list
            text: commentText.trim(),
            date: new Date().toLocaleString()
        });
    }

    // Redirect back to the main page to see the updated comment list
    res.redirect('/');
});

// Simple helper to prevent basic XSS injection in raw HTML rendering
function escapeHtml(text) {
    return text
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
}

// Start the server
app.listen(PORT, () => {
    console.log(`Server is running smoothly at http://localhost:${PORT}`);
});

