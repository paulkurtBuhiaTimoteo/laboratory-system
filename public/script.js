// Handle login
const loginForm = document.getElementById("loginForm");
if (loginForm) {
  loginForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const username = document.getElementById("username").value;
    const password = document.getElementById("password").value;

    const res = await fetch("/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password }),
    });
    const data = await res.json();

    if (data.success) {
      window.location.href = data.redirect;
    } else {
      alert(data.message);
    }
  });
}

// Handle issue report
const reportForm = document.getElementById("reportForm");
if (reportForm) {
  reportForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const pcNumber = document.getElementById("pcNumber").value;
    const room = document.getElementById("room").value;
    const description = document.getElementById("description").value;

    const res = await fetch("/report", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ pcNumber, room, description }),
    });

    const data = await res.json();
    alert(data.message);
    reportForm.reset();
  });
}

// Admin table
const issueList = document.getElementById("issueList");
if (issueList) {
  async function loadIssues() {
    const res = await fetch("/issues");
    const issues = await res.json();
    issueList.innerHTML = "";

    issues.forEach((issue) => {
      const row = document.createElement("tr");
      row.innerHTML = `
        <td>${issue.pcNumber}</td>
        <td>${issue.room}</td>
        <td>${issue.description}</td>
        <td>${issue.status}</td>
        <td>${issue.fixedDate}</td>
        <td>
          <button onclick="fixIssue(${issue.id})">Fix</button>
          <button onclick="deleteIssue(${issue.id})">Delete</button>
        </td>
      `;
      issueList.appendChild(row);
    });
  }

  loadIssues();

  window.fixIssue = async (id) => {
    await fetch("/fix", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ id }),
    });
    loadIssues();
  };

  window.deleteIssue = async (id) => {
    await fetch("/delete", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ id }),
    });
    loadIssues();
  };
}
