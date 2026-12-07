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
      document.querySelectorAll('.shelf-sec').forEach(function(s){
        var any=Array.prototype.some.call(s.querySelectorAll('.item'),function(it){return it.style.display!=='none'});
        s.style.display=any?'':'none';
        var j=document.querySelector('.jump a[href="#'+s.id+'"]');if(j)j.style.display=any?'':'none';
      });
    });
  });
});
