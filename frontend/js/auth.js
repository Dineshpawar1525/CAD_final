// === Connect Frontend to Flask Backend ===

const API_URL = "http://127.0.0.1:5000";  // Change to your EC2 public IP later

// ---------- SIGNUP ----------
async function handleSignup(event) {
  event.preventDefault();
  const name = document.getElementById("name").value;
  const email = document.getElementById("email").value;
  const password = document.getElementById("password").value;

  const response = await fetch(`${API_URL}/signup`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name, email, password }),
  });

  const data = await response.json();
  alert(data.message || data.error);
}

// ---------- LOGIN ----------
async function handleLogin(event) {
  event.preventDefault();
  const email = document.getElementById("email").value;
  const password = document.getElementById("password").value;

  const response = await fetch(`${API_URL}/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });

  const data = await response.json();
  if (data.message === "Login successful") {
    localStorage.setItem("userId", data.userId);
    alert("Login successful!");
    window.location.href = "courses.html"; // Redirect to courses page
  } else {
    alert(data.message);
  }
}

// ---------- ENROLL ----------
async function enrollCourse(courseId) {
  const userId = localStorage.getItem("userId");
  if (!userId) {
    alert("Please log in to enroll in a course.");
    window.location.href = "login.html";
    return;
  }

  const response = await fetch(`${API_URL}/enroll`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ userId, courseId }),
  });

  const data = await response.json();
  alert(data.message || data.error);
}
