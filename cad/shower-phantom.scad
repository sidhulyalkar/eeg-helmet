// S0 nonhuman packaging study in mm. No tolerances or wearable parts.
// +Y anterior, +Z superior. OpenSCAD Customizer or -D 'view="section"'.
view="exploded"; // [exploded,stacked,section,carrier,shell]
gap=29;
rx=84;
ry=100;
rz=104;
tip="wick"; // [wick,fingers]
$fn=48;
assert(rx>=75 && ry>=90 && rz>=95);
assert(gap>=0 && (tip=="wick" || tip=="fingers"));
assert(view=="exploded" || view=="stacked" || view=="section" || view=="carrier" || view=="shell");
lift=view=="exploded" ? gap : 0;
sites=[-47,10,49];

module surface(d){
    scale([rx+d,ry+d,rz+d]) sphere(1);
}
module dome(outer,inner){
    difference(){
        surface(outer);
        surface(inner);
        translate([-250,-250,-250]) cube([500,500,250]);
    }
}
module ring(r,w,h){
    difference(){
        cylinder(r=r,h=h);
        translate([0,0,-1]) cylinder(r=r-w,h=h+2);
    }
}
module at_sites(){
    for(a=sites,side=[-1,1])
        scale([rx,ry,rz]) rotate([a,0,0]) rotate([0,side*25,0])
        translate([0,0,1]) scale([1/rx,1/ry,1/rz]) children();
}
module rim(r,w,h){
    scale([1,(ry+r)/(rx+r),1]) ring(rx+r,w,h);
}
module carrier(){
    color("LightSeaGreen",.55) difference(){
        dome(7,5.5);
        at_sites() translate([0,0,-2]) cylinder(r=8,h=15);
    }
    at_sites(){
        color("Coral") ring(12,2,6);
        color("Gold"){
            translate([0,0,5]) cylinder(r=7,h=3);
            if(tip=="wick") cylinder(r=6,h=5.1);
            else for(x=[-3,0,3],y=[-3,0,3])
                translate([x,y,0]) cylinder(r=1,h=5.1);
        }
    }
    for(side=[-1,1])
        translate([side*(rx+1),0,12]) rotate([0,90,0])
            color("LightBlue") cylinder(r=8,h=5,center=true);
    color("Orange") rim(9,2,4);
}
module shell(){
    color("SkyBlue",.35){
        dome(25,23);
        // Flared drip edge, no seal claim.
        translate([0,0,-2]) rim(30,6,4);
    }
}
module instruments(){
    color("SteelBlue") translate([0,0,rz+14]) cube([38,26,10],center=true);
    color("Orange"){
        translate([0,-51,rz+3]) rotate([27,0,0]) cylinder(r=7,h=2);
        translate([0,19,rz+10]) cube([14,5,2],center=true);
    }
}
module assembly(){
    color("SlateGray") dome(0,-3);
    translate([0,0,lift]) carrier();
    translate([0,0,2*lift]) instruments();
    translate([0,0,3*lift]) shell();
}
if(view=="section") difference(){
    assembly();
    translate([-250,-250,-10]) cube([500,250,300]);
}
else if(view=="carrier") carrier();
else if(view=="shell") shell();
else assembly();
