/* =========================================================
   LEGALEASE ADMIN PANEL
   COMMON JAVASCRIPT
========================================================= */

document.addEventListener("DOMContentLoaded", function () {


    /* =====================================================
       SIDEBAR
    ===================================================== */

    const sidebar =
        document.getElementById("sidebar");

    const sidebarToggle =
        document.getElementById("sidebarToggle");


    if (sidebarToggle && sidebar) {

        sidebarToggle.addEventListener(
            "click",
            function () {

                sidebar.classList.toggle("show");

            }
        );

    }


    /* =====================================================
       CLOSE SIDEBAR ON MOBILE
    ===================================================== */

    const sidebarLinks =
        document.querySelectorAll(
            ".sidebar-link"
        );


    sidebarLinks.forEach(function (link) {

        link.addEventListener(
            "click",
            function () {

                if (
                    window.innerWidth <= 992 &&
                    sidebar
                ) {

                    sidebar.classList.remove(
                        "show"
                    );

                }

            }
        );

    });


    /* =====================================================
       CLOSE SIDEBAR WHEN CLICKING OUTSIDE
    ===================================================== */

    document.addEventListener(
        "click",
        function (event) {

            if (
                window.innerWidth <= 992 &&
                sidebar &&
                sidebar.classList.contains("show")
            ) {

                const clickedInsideSidebar =
                    sidebar.contains(event.target);

                const clickedToggle =
                    sidebarToggle &&
                    sidebarToggle.contains(event.target);


                if (
                    !clickedInsideSidebar &&
                    !clickedToggle
                ) {

                    sidebar.classList.remove(
                        "show"
                    );

                }

            }

        }
    );


    /* =====================================================
       ACTIVE SIDEBAR LINK
    ===================================================== */

    sidebarLinks.forEach(function (link) {

        link.addEventListener(
            "click",
            function () {

                sidebarLinks.forEach(
                    function (item) {

                        item.classList.remove(
                            "active"
                        );

                    }
                );


                this.classList.add(
                    "active"
                );

            }
        );

    });


    /* =====================================================
       PREVENT DOUBLE SUBMISSION
    ===================================================== */

    document.addEventListener(
        "submit",
        function (event) {

            const form =
                event.target;

            if (!form) {
                return;
            }


            const submitButtons =
                form.querySelectorAll(
                    'button[type="submit"]'
                );


            submitButtons.forEach(
                function (button) {

                    button.addEventListener(
                        "click",
                        function () {

                            setTimeout(
                                function () {

                                    button.disabled =
                                        true;

                                },
                                0
                            );

                        },
                        {
                            once: true
                        }
                    );

                }
            );

        }
    );


    /* =====================================================
       CONFIRM DELETE
    ===================================================== */

    document.addEventListener(
        "click",
        function (event) {

            const deleteButton =
                event.target.closest(
                    "[data-confirm-delete]"
                );


            if (!deleteButton) {
                return;
            }


            const message =
                deleteButton.dataset
                    .confirmDelete ||
                "Are you sure you want to delete this item?";


            const confirmed =
                window.confirm(message);


            if (!confirmed) {

                event.preventDefault();

            }

        }
    );


    /* =====================================================
       AUTO HIDE FLASH MESSAGES
    ===================================================== */

    const flashMessages =
        document.querySelectorAll(
            ".flash-message"
        );


    flashMessages.forEach(
        function (message) {

            setTimeout(
                function () {

                    message.style.opacity = "0";

                    message.style.transform =
                        "translateY(-10px)";


                    setTimeout(
                        function () {

                            message.remove();

                        },
                        300
                    );

                },
                4000
            );

        }
    );


});