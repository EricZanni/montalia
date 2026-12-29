"use strict";
/* Las letras de Vídeo con preguntas y Podcast, y los colores que se leen encima. Igual que en motor/letras.py y motor/base.py. */
/* nombre: letra fuerte, su grosor, letra normal, su grosor, cómo se llama aquí, tamaño. Igual que en motor/letras.py */
const LETRAS={moderna:['Poppins-Bold',0,'Poppins-Medium',0,'Moderna',.92],amable:['Quicksand',700,'Quicksand',600,'Amable',1],impacto:['BebasNeue',0,'Poppins-Medium',0,'Impacto',1.22],rotunda:['ArchivoBlack',0,'Figtree',600,'Rotunda',.9],revista:['Playfair',800,'Playfair',600,'De revista',1],clasica:['Lora',700,'Lora',500,'Clásica',1],digital:['Sora',800,'Sora',500,'Digital',.88],mano:['Kalam-Bold',0,'Kalam-Regular',0,'A mano',1],maquina:['JetBrainsMono',800,'JetBrainsMono',500,'De máquina',.84],potente:['Anton',0,'Oswald',500,'Potente',1.08],noticia:['Oswald',700,'Oswald',500,'De noticia',1.06],geometrica:['Montserrat',800,'Montserrat',600,'Directa',.88],tecnologica:['SpaceGrotesk',700,'SpaceGrotesk',500,'Tecnológica',.96],comic:['Bangers',0,'Baloo2',600,'De cómic',1.2],globo:['Baloo2',800,'Baloo2',600,'Globo',1.06],caligrafia:['Pacifico',0,'Quicksand',600,'Caligrafía',.88],apuntes:['Caveat',700,'Kalam-Regular',0,'Apuntes',1.3],portada:['DMSerif',0,'Lora',500,'De portada',1.04],cine:['Cinzel',800,'Cinzel',600,'De cine',.86]};
for(const [k,[g,gg,m,gm]] of Object.entries(LETRAS)){
  document.fonts.add(new FontFace('G-'+k,`url(/letras/${g}.ttf)`,gg?{weight:'100 900'}:{}));
  document.fonts.add(new FontFace('M-'+k,`url(/letras/${m}.ttf)`,gm?{weight:'100 900'}:{}));
}
const grosor=(k,fuerte)=>LETRAS[k][fuerte?1:3]||400;
document.fonts.forEach(f=>f.load().catch(()=>{}));
const rgb = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16));
const luz = c => { const v = rgb(c).map(x => x / 255).map(x => x <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2] };
const contraste = (a, b) => { const [x, y] = [luz(a), luz(b)].sort((p, q) => p - q); return (y + .05) / (x + .05) };
const seLee = f => contraste('#FFFFFF', f) >= 2.9 ? '#FFFFFF' : '#1A1817';
function aclara(c) { const b = rgb(c); for (let k = 0; k < 21; k++) { const x = '#' + b.map(v => Math.round(v + (255 - v) * k / 20).toString(16).padStart(2, '0')).join(''); if (contraste(x, '#26282C') >= 6.5) return x } return '#FFFFFF' }
