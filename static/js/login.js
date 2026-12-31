document.getElementById("loginForm").addEventListener("submit", function(e) {

    let email = document.getElementById("email").value.trim();
    let password = document.getElementById("password").value.trim();

    if (email === "" || password === "") {

        e.preventDefault();
        alert("Please fill all fields");

    }

});