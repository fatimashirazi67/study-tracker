document.addEventListener("DOMContentLoaded", function () {

    // CONFIRM DELETE
    let deleteLinks = document.querySelectorAll("a[href*='/delete/']");

    deleteLinks.forEach(function(link) {
        link.addEventListener("click", function(e) {
            let confirmDelete = confirm("Are you sure you want to delete this session?");
            if (!confirmDelete) {
                e.preventDefault();
            }
        });
    });

});