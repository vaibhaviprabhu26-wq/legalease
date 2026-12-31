/*=========================================
        ELEMENTS
=========================================*/

const form = document.getElementById("changePasswordForm");

const newPassword = document.getElementById("newPassword");

const confirmPassword = document.getElementById("confirmPassword");

const passwordError = document.getElementById("passwordError");

const strengthFill = document.getElementById("strengthFill");

const strengthText = document.getElementById("strengthText");


/*=========================================
        SHOW / HIDE PASSWORD
=========================================*/

function togglePassword(id, element) {

    const input = document.getElementById(id);

    const icon = element.querySelector("i");

    if (input.type === "password") {

        input.type = "text";

        icon.classList.remove("fa-eye");

        icon.classList.add("fa-eye-slash");

    } else {

        input.type = "password";

        icon.classList.remove("fa-eye-slash");

        icon.classList.add("fa-eye");

    }
}


/*=========================================
        PASSWORD STRENGTH
=========================================*/

newPassword.addEventListener("input", () => {

    const password = newPassword.value;

    if (password.length === 0) {

        strengthFill.style.width = "0%";

        strengthText.innerHTML = "Password Strength";

        return;
    }

    let score = 0;

    if (password.length >= 8) score++;

    if (/[A-Z]/.test(password)) score++;

    if (/[a-z]/.test(password)) score++;

    if (/[0-9]/.test(password)) score++;

    if (/[!@#$%^&*()_+\-=[\]{};':"\\|,.<>/?]/.test(password)) score++;


    switch (score) {

        case 1:

            strengthFill.style.width = "20%";

            strengthFill.style.background = "#ff3b30";

            strengthText.innerHTML = "Very Weak";

            break;


        case 2:

            strengthFill.style.width = "40%";

            strengthFill.style.background = "#ff9500";

            strengthText.innerHTML = "Weak";

            break;


        case 3:

            strengthFill.style.width = "60%";

            strengthFill.style.background = "#FFD60A";

            strengthText.innerHTML = "Medium";

            break;


        case 4:

            strengthFill.style.width = "80%";

            strengthFill.style.background = "#34C759";

            strengthText.innerHTML = "Strong";

            break;


        case 5:

            strengthFill.style.width = "100%";

            strengthFill.style.background = "#00C853";

            strengthText.innerHTML = "Very Strong";

            break;
    }

});


/*=========================================
        LIVE PASSWORD MATCH
=========================================*/

confirmPassword.addEventListener("input", () => {

    if (confirmPassword.value === "") {

        passwordError.innerHTML = "";

        return;
    }

    if (newPassword.value !== confirmPassword.value) {

        passwordError.innerHTML = "Passwords do not match.";

    } else {

        passwordError.innerHTML = "";

    }

});


/*=========================================
        FORM VALIDATION
=========================================*/

form.addEventListener("submit", function (e) {

    passwordError.innerHTML = "";

    const password = newPassword.value.trim();

    const confirm = confirmPassword.value.trim();


    /* Empty password */

    if (password === "") {

        e.preventDefault();

        passwordError.innerHTML =
            "Please enter new password.";

        return;
    }


    /* Minimum length */

    if (password.length < 8) {

        e.preventDefault();

        passwordError.innerHTML =
            "Password must contain at least 8 characters.";

        return;
    }


    /* Uppercase */

    if (!/[A-Z]/.test(password)) {

        e.preventDefault();

        passwordError.innerHTML =
            "Password must contain one uppercase letter.";

        return;
    }


    /* Lowercase */

    if (!/[a-z]/.test(password)) {

        e.preventDefault();

        passwordError.innerHTML =
            "Password must contain one lowercase letter.";

        return;
    }


    /* Number */

    if (!/[0-9]/.test(password)) {

        e.preventDefault();

        passwordError.innerHTML =
            "Password must contain one number.";

        return;
    }


    /* Special character */

    if (!/[!@#$%^&*()_+\-=[\]{};':"\\|,.<>/?]/.test(password)) {

        e.preventDefault();

        passwordError.innerHTML =
            "Password must contain one special character.";

        return;
    }


    /* Confirm password */

    if (confirm === "") {

        e.preventDefault();

        passwordError.innerHTML =
            "Please confirm your password.";

        return;
    }


    /* Password match */

    if (password !== confirm) {

        e.preventDefault();

        passwordError.innerHTML =
            "Passwords do not match.";

        return;
    }


    /*
        Validation successful.

        DO NOT use e.preventDefault() here.

        Flask will receive the POST request
        and update MongoDB.
    */

});