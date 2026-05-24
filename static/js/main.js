/**
 * Blood Bank Management System - Common JavaScript
 */

// Auto-fill blood group when donor is selected on donation form
document.addEventListener('DOMContentLoaded', function () {
    const donorSelect = document.getElementById('donorSelect');
    const bloodGroupSelect = document.getElementById('bloodGroupSelect');

    if (donorSelect && bloodGroupSelect) {
        donorSelect.addEventListener('change', function () {
            const option = donorSelect.options[donorSelect.selectedIndex];
            const group = option.getAttribute('data-group');
            if (group) {
                for (let i = 0; i < bloodGroupSelect.options.length; i++) {
                    if (bloodGroupSelect.options[i].value === group) {
                        bloodGroupSelect.selectedIndex = i;
                        break;
                    }
                }
            }
        });
    }
});
