 // Basic functionality to show different steps
 const steps = document.querySelectorAll('.form-step');
 const progressSteps = document.querySelectorAll('.progress-step');
 const progressLines = document.querySelectorAll('.progress-line');

 function showStep(stepNumber) {
     steps.forEach((step) => step.classList.remove('active'));
     steps[stepNumber - 1].classList.add('active');

     // Update progress indicators
     progressSteps.forEach((step, index) => {
         if (index < stepNumber) {
             step.classList.add('step-active');
         } else {
             step.classList.remove('step-active');
         }
     });

     // Update progress lines
     progressLines.forEach((line, index) => {
         if (index < stepNumber - 1) {
             line.classList.add('line-active');
         } else {
             line.classList.remove('line-active');
         }
     });
 }

 // Add event listeners for form navigation
 document.querySelectorAll('.btn-verify').forEach(button => {
     button.addEventListener('click', (e) => {
         e.preventDefault();
         const currentStep = parseInt(document.querySelector('.form-step.active').id.split('-')[1]);
         if (currentStep < 4) {
             showStep(currentStep + 1);
         }
     });
 });