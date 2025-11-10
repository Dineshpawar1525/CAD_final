// js/profile-navbar.js
document.addEventListener("DOMContentLoaded", () => {
    const user = JSON.parse(localStorage.getItem("user"));
    const nav = document.querySelector(".navbar-nav");

    if (user) {
        const profileHTML = `
            <div class="nav-item dropdown">
                <a href="#" class="nav-link dropdown-toggle" data-bs-toggle="dropdown">
                    <i class="fa fa-user"></i> ${user.name || user.email}
                </a>
                <div class="dropdown-menu fade-down m-0">
                    <a href="profile.html" class="dropdown-item">My Profile</a>
                    <a href="#" class="dropdown-item" id="logoutBtn">Logout</a>
                </div>
            </div>
        `;
        const oldLogin = nav.querySelector('a[href="login.html"]');
        if (oldLogin) oldLogin.outerHTML = profileHTML;
    }

    // Handle logout
    document.body.addEventListener("click", (e) => {
        if (e.target.id === "logoutBtn") {
            localStorage.removeItem("user");
            window.location.href = "login.html";
        }
    });
});
