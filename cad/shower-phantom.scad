// S0 exploded packaging study, mm. Not tooling or wearable geometry.
// +Y anterior, +Z superior. Change gap to 0 to inspect nominal stack.
gap=25;
rx=84; ry=100; rz=104;
$fn=64;
module dome(offset,wall){
    difference(){
        scale([rx+offset,ry+offset,rz+offset]) sphere(1);
        scale([rx+offset-wall,ry+offset-wall,rz+offset-wall]) sphere(1);
        translate([-200,-200,-200]) cube([400,400,200]);
    }
}
module ring(r,w,h){
    difference(){
        cylinder(r=r,h=h);
        translate([0,0,-1]) cylinder(r=r-w,h=h+2);
    }
}
color("SlateGray") dome(0,3);
translate([0,0,gap]){
    color("LightSeaGreen",.45) dome(7,1.5);
    // Contacts and isolation lips, anterior to posterior pairs.
    for (a=[-47,10,49], side=[-1,1])
        scale([rx,ry,rz]) rotate([a,0,0]) rotate([0,side*25,0])
        translate([0,0,1]) scale([1/rx,1/ry,1/rz]){
            color("Gold") cylinder(r=7,h=6);
            color("Coral") ring(12,2,6);
        }
    for(side=[-1,1])
        translate([side*(rx+2),0,12]) rotate([0,90,0])
            color("LightBlue") cylinder(r=8,h=5,center=true);
    color("Orange") scale([1,ry/rx,1]) ring(rx+9,2,4);
}
translate([0,0,2*gap]){
    color("SteelBlue") translate([0,0,rz+12]) cube([38,26,10],center=true);
    color("Orange") translate([0,-57,rz-3]) rotate([32,0,0]) cylinder(r=8,h=2);
}
translate([0,0,3*gap]) color("SkyBlue",.35) dome(22,2);
