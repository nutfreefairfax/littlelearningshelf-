document.addEventListener('DOMContentLoaded',function(){
  var btns=document.querySelectorAll('.ages button');
  var items=document.querySelectorAll('.item[data-ages]');
  btns.forEach(function(b){
    b.addEventListener('click',function(){
      btns.forEach(function(x){x.classList.remove('on')});
      b.classList.add('on');
      var a=b.getAttribute('data-age');
      items.forEach(function(it){
        var ok=a==='all'||it.getAttribute('data-ages').split(' ').indexOf(a)>-1;
        it.style.display=ok?'':'none';
      });
    });
  });
});
