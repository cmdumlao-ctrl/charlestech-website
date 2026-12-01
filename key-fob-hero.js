(()=>{'use strict';
const hero=document.getElementById('keyFobHero');if(!hero)return;
const photo=new Image();
photo.onload=()=>{
 try{
  const w=photo.naturalWidth,h=photo.naturalHeight,canvas=document.createElement('canvas');
  canvas.width=w;canvas.height=h;const ctx=canvas.getContext('2d',{willReadFrequently:true});ctx.drawImage(photo,0,0);
  const im=ctx.getImageData(0,0,w,h),p=im.data,n=w*h,seen=new Uint8Array(n),queue=new Int32Array(n);let read=0,write=0;
  // Flood only the pale, low-saturation studio background connected to the outer border.
  function visit(i){if(seen[i])return;seen[i]=1;const j=i*4,r=p[j],g=p[j+1],b=p[j+2],lo=Math.min(r,g,b),hi=Math.max(r,g,b);if(p[j+3]===0||(lo>=190&&hi-lo<=28)){queue[write++]=i}}
  for(let x=0;x<w;x++){visit(x);visit((h-1)*w+x)}for(let y=0;y<h;y++){visit(y*w);visit(y*w+w-1)}
  while(read<write){const i=queue[read++],x=i%w,y=Math.floor(i/w);p[i*4+3]=0;if(x>0)visit(i-1);if(x<w-1)visit(i+1);if(y>0)visit(i-w);if(y<h-1)visit(i+w)}
  // Keep the enclosed silver highlights and touchscreen intact.
  if(write<n*.03||write>n*.85)throw Error('Unexpected background coverage');
  ctx.putImageData(im,0,0);
  hero.width=w;hero.height=h;hero.src=canvas.toDataURL('image/png');hero.alt='CharlesTech digital smart LCD touchscreen key fob product design';hero.classList.add('product-photo');
 }catch(e){hero.width=photo.naturalWidth;hero.height=photo.naturalHeight;hero.src=photo.src;hero.classList.add('product-photo','photo-fallback')}
};photo.src='artwork/charlestech-smart-key-fob.webp';
})();