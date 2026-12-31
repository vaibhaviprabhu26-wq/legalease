/* ==========================================
   LEXORA | Criminal Law Page
   criminal.js - Part 1
========================================== */

/* ===========================
   AOS
=========================== */

AOS.init({

    duration: 1000,
    once: true,
    easing: "ease-in-out"

});


/* ===========================
   Navbar Scroll Effect
=========================== */

const navbar = document.querySelector(".navbar");

window.addEventListener("scroll", () => {

    if (window.scrollY > 80) {

        navbar.classList.add("navbar-scrolled");

    } else {

        navbar.classList.remove("navbar-scrolled");

    }

});


/* ===========================
   Smooth Scroll
=========================== */

document.querySelectorAll('a[href^="#"]').forEach(anchor => {

    anchor.addEventListener("click", function (e) {

        e.preventDefault();

        const target = document.querySelector(this.getAttribute("href"));

        if (target) {

            target.scrollIntoView({

                behavior: "smooth"

            });

        }

    });

});


/* ===========================
   Scroll Down Button
=========================== */

const scrollDown = document.querySelector(".scroll-down");

if (scrollDown) {

    scrollDown.addEventListener("click", () => {

        const about = document.querySelector("#about");

        if (about) {

            about.scrollIntoView({

                behavior: "smooth"

            });

        }

    });

}


/* ===========================
   Hero Button Hover Effect
=========================== */

const buttons = document.querySelectorAll(".primary-btn,.secondary-btn");

buttons.forEach(button => {

    button.addEventListener("mouseenter", () => {

        button.style.transform = "translateY(-5px)";

    });

    button.addEventListener("mouseleave", () => {

        button.style.transform = "";

    });

});


/* ===========================
   Reveal Hero Image
=========================== */

window.addEventListener("load", () => {

    const heroImage = document.querySelector(".hero-right img");

    if (heroImage) {

        heroImage.style.opacity = "0";
        heroImage.style.transform = "translateX(80px)";

        setTimeout(() => {

            heroImage.style.transition = "1.2s";

            heroImage.style.opacity = "1";
            heroImage.style.transform = "translateX(0)";

        }, 300);

    }

});
/* ==========================================
        FAQ Accordion
========================================== */

const faqItems = document.querySelectorAll(".faq-item");

faqItems.forEach(item => {

    const question = item.querySelector(".faq-question");
    const answer = item.querySelector(".faq-answer");

    question.addEventListener("click", () => {

        faqItems.forEach(faq => {

            if(faq !== item){

                faq.classList.remove("active");
                faq.querySelector(".faq-answer").style.maxHeight = null;

            }

        });

        item.classList.toggle("active");

        if(item.classList.contains("active")){

            answer.style.maxHeight = answer.scrollHeight + "px";

        }else{

            answer.style.maxHeight = null;

        }

    });

});
/*=========================================
        BACK TO TOP
=========================================*/

const topBtn = document.querySelector(".top-btn");

window.addEventListener("scroll",()=>{

    if(window.scrollY>500){

        topBtn.classList.add("show");

    }

    else{

        topBtn.classList.remove("show");

    }

});

topBtn.addEventListener("click",()=>{

    window.scrollTo({

        top:0,

        behavior:"smooth"

    });

});