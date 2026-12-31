/* Forgot Password form validation (email and OTP stages). */
document.addEventListener("DOMContentLoaded", function () {
    const emailForm = document.getElementById("forgotForm");
    const email = document.getElementById("email");
    const emailError = document.getElementById("emailError");

    if (emailForm && email) {
        emailForm.addEventListener("submit", function (event) {
            const value = email.value.trim();
            const valid = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value);
            if (!valid) {
                event.preventDefault();
                if (emailError) emailError.textContent = "Enter a valid registered email address.";
                email.focus();
                return;
            }
            const button = emailForm.querySelector("button[type='submit']");
            if (button) {
                button.disabled = true;
                button.textContent = "Sending OTP...";
            }
        });
    }

    const otpForm = document.getElementById("otpForm");
    const otp = document.getElementById("otp");
    const otpError = document.getElementById("otpError");

    if (otpForm && otp) {
        otp.addEventListener("input", function () {
            this.value = this.value.replace(/\D/g, "").slice(0, 6);
        });
        otpForm.addEventListener("submit", function (event) {
            if (!/^\d{6}$/.test(otp.value.trim())) {
                event.preventDefault();
                if (otpError) otpError.textContent = "Enter the 6-digit OTP.";
                otp.focus();
                return;
            }
            const button = otpForm.querySelector("button[type='submit']");
            if (button) {
                button.disabled = true;
                button.textContent = "Verifying...";
            }
        });
    }
});
