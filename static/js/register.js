document.getElementById("registerForm").addEventListener("submit", function (e) {

    let name = document.getElementById("name").value.trim();
    let email = document.getElementById("email").value.trim();
    let mobile = document.getElementById("mobile").value.trim();
    let password = document.getElementById("password").value;
    let confirmPassword = document.getElementById("confirmPassword").value;

    if (name === "" || email === "" || mobile === "" || password === "" || confirmPassword === "") {
        e.preventDefault();
        showMessage("Please fill all fields", "error");
        return;
    }

    if (password.length < 6) {
        e.preventDefault();
        showMessage("Password must be minimum 6 characters", "error");
        return;
    }

    if (password !== confirmPassword) {
        e.preventDefault();
        showMessage("Password does not match", "error");
        return;
    }

    if (mobile.length !== 10) {
        e.preventDefault();
        showMessage("Enter valid mobile number", "error");
        return;
    }

    // जर सर्व validation बरोबर असेल,
    // तर form Flask कडे submit होईल.
});

function showMessage(message, type) {
    let msg = document.getElementById("message");
    msg.innerHTML = message;
    msg.className = type;
}