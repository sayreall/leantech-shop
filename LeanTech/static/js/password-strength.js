function checkPasswordStrength(password) {
    const strengthBar = document.querySelector('.strength-bar');
    const strengthText = document.querySelector('.password-strength-text');
    
    // Check requirements
    const hasLength = password.length >= 8;
    const hasUpper = /[A-Z]/.test(password);
    const hasLower = /[a-z]/.test(password);
    const hasNumber = /[0-9]/.test(password);
    const hasSpecial = /[!@#$%^&*(),.?":{}|<>]/.test(password);

    // Update requirement indicators
    document.getElementById('length').className = hasLength ? 'valid' : '';
    document.getElementById('uppercase').className = hasUpper ? 'valid' : '';
    document.getElementById('lowercase').className = hasLower ? 'valid' : '';
    document.getElementById('number').className = hasNumber ? 'valid' : '';
    document.getElementById('special').className = hasSpecial ? 'valid' : '';

    // Calculate strength
    let strength = 0;
    if (hasLength) strength += 20;
    if (hasUpper) strength += 20;
    if (hasLower) strength += 20;
    if (hasNumber) strength += 20;
    if (hasSpecial) strength += 20;

    // Update strength bar
    strengthBar.style.width = `${strength}%`;
    
    // Remove previous classes
    strengthBar.className = 'strength-bar';
    
    // Add appropriate class and text
    if (strength === 0) {
        strengthBar.classList.add('strength-very-weak');
        strengthText.textContent = 'Very Weak';
        strengthText.style.color = '#dc3545';
    } else if (strength <= 20) {
        strengthBar.classList.add('strength-very-weak');
        strengthText.textContent = 'Very Weak';
        strengthText.style.color = '#dc3545';
    } else if (strength <= 40) {
        strengthBar.classList.add('strength-weak');
        strengthText.textContent = 'Weak';
        strengthText.style.color = '#ffc107';
    } else if (strength <= 60) {
        strengthBar.classList.add('strength-medium');
        strengthText.textContent = 'Medium';
        strengthText.style.color = '#fd7e14';
    } else if (strength <= 80) {
        strengthBar.classList.add('strength-strong');
        strengthText.textContent = 'Strong';
        strengthText.style.color = '#28a745';
    } else {
        strengthBar.classList.add('strength-very-strong');
        strengthText.textContent = 'Very Strong';
        strengthText.style.color = '#20c997';
    }
}

function checkPasswordMatch() {
    const newPassword = document.getElementById('newPasswordNew').value;
    const confirmPassword = document.getElementById('confirmPasswordNew').value;
    const matchText = document.querySelector('.password-match-text');

    if (confirmPassword === '') {
        matchText.textContent = '';
        return;
    }

    if (newPassword === confirmPassword) {
        matchText.textContent = 'Passwords match';
        matchText.style.color = '#28a745';
    } else {
        matchText.textContent = 'Passwords do not match';
        matchText.style.color = '#dc3545';
    }
} 