const express = require("express");
const bodyParser = require("body-parser");
const path = require("path");

const app = express();
const PORT = 3000;

// Middleware
app.use(bodyParser.urlencoded({ extended: true }));
app.use(bodyParser.json());
app.use(express.static(path.join(__dirname, "public")));

let issues = [];

// Serve login as default page
app.get("/", (req, res) => {
  res.sendFile(path.join(__dirname, "public", "login.html"));
});

// Login route
app.post("/login", (req, res) => {
  const { username, password } = req.body;

  if (
    (username === "admin" || username === "teacher" || username === "student") &&
    password === "password123"
  ) {
    let redirectPage =
      username === "admin"
        ? "admin.html"
        : username === "teacher"
        ? "admin.html"
        : "student.html";
    return res.json({ success: true, redirect: redirectPage });
  }

  res.json({ success: false, message: "Invalid username or password" });
});

// Student submit issue
app.post("/report", (req, res) => {
  const { pcNumber, room, description } = req.body;
  const newIssue = {
    id: Date.now(),
    pcNumber,
    room,
    description,
    status: "Pending",
    fixedDate: "",
  };
  issues.push(newIssue);
  res.json({ success: true, message: "Issue reported successfully" });
});

// Admin fetch issues
app.get("/issues", (req, res) => {
  res.json(issues);
});

// Admin mark as fixed
app.post("/fix", (req, res) => {
  const { id } = req.body;
  const issue = issues.find((i) => i.id === id);
  if (issue) {
    issue.status = "Fixed";
    issue.fixedDate = new Date().toLocaleString();
  }
  res.json({ success: true });
});

// Admin delete issue
app.post("/delete", (req, res) => {
  const { id } = req.body;
  issues = issues.filter((i) => i.id !== id);
  res.json({ success: true });
});

app.listen(PORT, () =>
  console.log(`🚀 Server running at http://localhost:${PORT}`)
);
