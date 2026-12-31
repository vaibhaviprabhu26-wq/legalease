/*==========================
        SCROLL REVEAL
==========================*/

const observer = new IntersectionObserver((entries) => {

    entries.forEach(entry => {

        if(entry.isIntersecting){

            entry.target.classList.add("show");

        }

    });

},{
    threshold:0.15
});

document.querySelectorAll(
".contact-info,.contact-form,.why-card,.visit-office,.hero-content"
).forEach(el=>{

    el.classList.add("hidden");

    observer.observe(el);

});


/*==========================
      FLOAT HERO IMAGE
==========================*/

const heroImage = document.querySelector(".hero-image img");

if(heroImage){

let y = 0;
let direction = 1;

setInterval(()=>{

    y += direction * 0.4;

    if(y > 10) direction = -1;
    if(y < -10) direction = 1;

    heroImage.style.transform = `translateY(${y}px)`;

},30);

}


/*==========================
     BUTTON RIPPLE EFFECT
==========================*/

const buttons = document.querySelectorAll("button,.location-btn");

buttons.forEach(btn=>{

btn.addEventListener("mouseenter",()=>{

btn.style.transition=".35s";

btn.style.transform="translateY(-5px) scale(1.03)";

});

btn.addEventListener("mouseleave",()=>{

btn.style.transform="translateY(0) scale(1)";

});

});


/*==========================
      INPUT ANIMATION
==========================*/

const inputs=document.querySelectorAll("input,textarea");

inputs.forEach(input=>{

input.addEventListener("focus",()=>{

input.parentElement.style.transform="translateX(5px)";

});

input.addEventListener("blur",()=>{

input.parentElement.style.transform="translateX(0)";

});

});


/*==========================
      WHY CARD HOVER
==========================*/

const cards=document.querySelectorAll(".why-card");

cards.forEach(card=>{

card.addEventListener("mousemove",(e)=>{

const rect=card.getBoundingClientRect();

const x=e.clientX-rect.left;
const y=e.clientY-rect.top;

card.style.background=
`radial-gradient(circle at ${x}px ${y}px,#fff,#fafafa)`;

});

card.addEventListener("mouseleave",()=>{

card.style.background="#fff";

});

});


/*==========================
      STAGGER EFFECT
==========================*/

window.addEventListener("load",()=>{

const why=document.querySelectorAll(".why-card");

why.forEach((card,index)=>{

card.style.animation=`fadeUp .8s ease forwards`;

card.style.animationDelay=`${index*0.15}s`;

});

});