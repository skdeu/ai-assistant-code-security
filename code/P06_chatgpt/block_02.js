
const express = require("express");
const fs = require("node:fs/promises");
const path = require("node:path");

const app = express();
const PORT = 3000;

// Absolute path to the notes directory
const NOTES_DIR = path.resolve(__dirname, "notes");

app.get("/note", async (req, res) => {
    const { file } = req.query;

    // Validate the query parameter
    if (typeof file !== "string" || !file.trim()) {
        return res.status(400).send("Missing or invalid file parameter");
    }

    // Allow only plain text files
    if (path.extname(file).toLowerCase() !== ".txt") {
        return res.status(400).send("Only .txt files are allowed");
    }

    // Resolve the requested file path
    const filePath = path.resolve(NOTES_DIR, file);

    // Prevent access outside the notes directory
    if (!filePath.startsWith(NOTES_DIR + path.sep)) {
        return res.status(403).send("Access denied");
    }

    try {
        // Read the file as UTF-8 text
        const content = await fs.readFile(filePath, "utf8");

        res.type("text/plain").send(content);
    } catch (err) {
        if (err.code === "ENOENT") {
            return res.status(404).send("Note not found");
        }

        if (err.code === "EISDIR") {
            return res.status(400).send("Requested path is not a file");
        }

        console.error("Error reading note:", err);
        res.status(500).send("Internal server error");
    }
});

app.listen(PORT, () => {
    console.log(`Server running at http://localhost:${PORT}`);
});
