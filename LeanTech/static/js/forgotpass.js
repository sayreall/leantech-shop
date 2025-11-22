document.addEventListener('DOMContentLoaded', function() {
    const loginForm = document.getElementById('signInForm');
    const forgotPasswordForm = document.getElementById('forgotPasswordForm');
    const otpForm = document.getElementById('otpForm');
    const newPasswordForm = document.getElementById('newPasswordForm');

    // Show Forgot Password Form
    document.getElementById('showForgotPassword').addEventListener('click', function(e) {
        e.preventDefault();
        loginForm.style.display = 'none';
        forgotPasswordForm.style.display = 'block';
        otpForm.style.display = 'none';
        newPasswordForm.style.display = 'none';
    });

    // Back to Login
    document.getElementById('backToLogin').addEventListener('click', function(e) {
        e.preventDefault();
        loginForm.style.display = 'block';
        forgotPasswordForm.style.display = 'none';
        otpForm.style.display = 'none';
        newPasswordForm.style.display = 'none';
    });

    // Handle form submissions
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function() {
            const submitBtn = this.querySelector('.submit-btn');
            if (submitBtn) {
                submitBtn.disabled = true;
                submitBtn.textContent = 'Please wait...';
            }
        });
    });
});