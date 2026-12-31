/* ==========================================
            PAGE SWITCHING
========================================== */

function showPage(pageId, element = null) {

    // Hide all pages
    const pages = document.querySelectorAll(".page");

    pages.forEach(page => {
        page.classList.remove("active-page");
    });

    // Show selected page
    document.getElementById(pageId).classList.add("active-page");


    // Remove active menu
    const menu = document.querySelectorAll(".menu li");

    menu.forEach(item => {
        item.classList.remove("active");
    });

    // Add active menu
    if (element) {

        element.classList.add("active");

    }

}


/* ==========================================
            CASE DETAILS
========================================== */

function showCaseDetails(caseId){

    /*
        Later Flask + MongoDB

        Fetch Case Details using caseId
    */

    document.querySelectorAll(".page").forEach(page=>{

        page.classList.remove("active-page");

    });

    document
    .getElementById("caseDetails")
    .classList
    .add("active-page");

}

document.querySelectorAll(".delete-btn").forEach(button => {

    button.addEventListener("click", function(e){

        if(!confirm("Are you sure you want to delete this appointment?")){

            e.preventDefault();

        }

    });

});


/* ==========================================
            BACK TO CASES
========================================== */

function backToCases(){

    document.querySelectorAll(".page").forEach(page=>{

        page.classList.remove("active-page");

    });

    document
    .getElementById("cases")
    .classList
    .add("active-page");

}


/* ==========================================
            LOGOUT POPUP
========================================== */

function showLogout(){

    document
    .getElementById("logoutPopup")
    .style.display="flex";

}


/* ==========================================
            CLOSE POPUP
========================================== */

function closeLogout(){

    document
    .getElementById("logoutPopup")
    .style.display="none";

}


/* ==========================================
      CLOSE POPUP ON OUTSIDE CLICK
========================================== */

window.onclick=function(event){

    let popup=document.getElementById("logoutPopup");

    if(event.target==popup){

        popup.style.display="none";

    }

}


/* ==========================================
        DEFAULT PAGE
========================================== */

window.onload=function(){

    document
    .getElementById("profile")
    .classList
    .add("active-page");

}