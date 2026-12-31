/*=========================================
APPOINTMENT.JS
=========================================*/

const form = document.getElementById("appointmentForm");

const nameInput = document.getElementById("name");
const emailInput = document.getElementById("email");
const phoneInput = document.getElementById("phone");
const addressInput = document.getElementById("address");
const dateInput = document.getElementById("date");
const timeInput = document.getElementById("time");
const caseTypeInput = document.getElementById("caseType");
const descriptionInput = document.getElementById("description");

/*=========================================
DATE LIMIT
Tomorrow → Next 30 Days
=========================================*/

const today = new Date();

const tomorrow = new Date(today);
tomorrow.setDate(today.getDate() + 1);

const maxDate = new Date(today);
maxDate.setDate(today.getDate() + 30);

dateInput.min = formatDate(tomorrow);
dateInput.max = formatDate(maxDate);

function formatDate(date) {

    let month = String(date.getMonth() + 1).padStart(2, "0");
    let day = String(date.getDate()).padStart(2, "0");

    return `${date.getFullYear()}-${month}-${day}`;

}

/*=========================================
FORM VALIDATION
=========================================*/

form.addEventListener("submit", function (e) {

    let valid = true;

    /* NAME */

    const nameRegex = /^[A-Za-z ]{3,}$/;

    if (!nameRegex.test(nameInput.value.trim())) {

        setError(nameInput, "Enter valid full name.");
        valid = false;

    } else {

        setSuccess(nameInput);

    }

    /* EMAIL */

    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

    if (!emailRegex.test(emailInput.value.trim())) {

        setError(emailInput, "Enter valid email.");
        valid = false;

    } else {

        setSuccess(emailInput);

    }

    /* PHONE */

    const phoneRegex = /^[6-9][0-9]{9}$/;

    if (!phoneRegex.test(phoneInput.value.trim())) {

        setError(phoneInput, "Enter valid mobile number.");
        valid = false;

    } else {

        setSuccess(phoneInput);

    }

    /* ADDRESS */

    if (addressInput.value.trim().length < 10) {

        setError(addressInput, "Address must be minimum 10 characters.");
        valid = false;

    } else {

        setSuccess(addressInput);

    }

    /* CASE TYPE */

    if (caseTypeInput.value === "") {

        setError(caseTypeInput, "Select case type.");
        valid = false;

    } else {

        setSuccess(caseTypeInput);

    }

    /* DESCRIPTION */

    if (descriptionInput.value.trim().length < 20) {

        setError(descriptionInput, "Minimum 20 characters required.");
        valid = false;

    } else {

        setSuccess(descriptionInput);

    }

    /* DATE */

    if (dateInput.value === "") {

        setError(dateInput, "Select appointment date.");
        valid = false;

    } else {

        const selectedDate = new Date(dateInput.value);

        if (selectedDate.getDay() === 0) {

            setError(dateInput, "Appointments are not available on Sunday.");
            valid = false;

        } else {

            setSuccess(dateInput);

        }

    }

    /* TIME */

    if (timeInput.value === "") {

        setError(timeInput, "Select appointment time.");
        valid = false;

    } else {

        setSuccess(timeInput);

    }

    /* SUBMIT */

    if (!valid) {

        e.preventDefault();

    }

});

/*=========================================
ERROR FUNCTION
=========================================*/

function setError(element, message) {

    const inputBox = element.parentElement;

    const small = inputBox.querySelector("small");

    inputBox.classList.add("error");
    inputBox.classList.remove("success");

    small.innerText = message;

}

/*=========================================
SUCCESS FUNCTION
=========================================*/

function setSuccess(element) {

    const inputBox = element.parentElement;

    const small = inputBox.querySelector("small");

    inputBox.classList.remove("error");
    inputBox.classList.add("success");

    small.innerText = "";

}

/*=========================================
LIVE VALIDATION
=========================================*/

const inputs = document.querySelectorAll("input, textarea, select");

inputs.forEach(input => {

    input.addEventListener("input", () => {

        input.parentElement.classList.remove("error");

    });

});

/*=========================================
SUNDAY CHECK
=========================================*/

dateInput.addEventListener("change", function () {

    const selectedDate = new Date(this.value);

    if (selectedDate.getDay() === 0) {

        alert("Appointments are not available on Sundays.");

        this.value = "";

        this.focus();

    }

});

/*=========================================
FAQ
=========================================*/

const faqs = document.querySelectorAll(".faq");

faqs.forEach(faq => {

    faq.addEventListener("click", () => {

        faq.classList.toggle("active");

    });

});