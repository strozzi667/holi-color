(function(){
  const root=document.documentElement;
  const saved=localStorage.getItem("holi-color-theme");
  if(saved==="dark")root.setAttribute("data-theme","dark");
  const toggle=document.querySelector(".theme-toggle");
  if(toggle){
    toggle.addEventListener("click",function(){
      const dark=root.getAttribute("data-theme")==="dark";
      if(dark){root.removeAttribute("data-theme");localStorage.setItem("holi-color-theme","light");}
      else{root.setAttribute("data-theme","dark");localStorage.setItem("holi-color-theme","dark");}
    });
  }
})();
