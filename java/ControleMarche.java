import java.nio.*;
import java.nio.file.*;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.*;
import net.minecraft.core.*;
import net.minecraft.core.registries.*;
import net.minecraft.world.level.*;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.state.*;
/** parcours a pied de toute la ville avec les vraies formes de collision du jeu */ public class ControleMarche {
    static final int X0=-48,Z0=-48,Y0=48,NX=1008,NZ=1216;
    static int NY;
    static float[] lo,hi;
    static boolean[] cl,wa;
    static ShortBuffer A;

    static int id(int x,int y,int z) {
        return (x<0||z<0||x>=NX||z>=NZ||y<0)?-1:y>=NY?0:A.get((y*NZ+z)*NX+x)&0xffff;
    }

    static float flo(int x,int y,int z) {
        // hauteur des pieds si on peut se tenir dans cette case, sinon -1
        int i=id(x,y,z);
        if(i<0||wa[i])return -1;
        if(hi[i]>0) {
            return hi[i]<1&&lo[i]<=0.01f?y+hi[i]:-1;
        }
        int b=id(x,y-1,z);
        if(b<0)return -1;
        if(hi[b]>=1)return hi[b]>1.01f?-1:y;
        return -1;
    }

    static boolean free(int x,int z,float a,float b) {
        a+=.01f;
        b-=.01f;
        for(int k=(int)Math.floor(a)-1;k<=(int)Math.floor(b);k++) {
            int i=id(x,k,z);
            if(i<0)return false;
            if(hi[i]>0&&k+lo[i]<b&&k+hi[i]>a)return false;
        }
        return true;
    }

    static boolean clm(int x,int y,int z) {
        int i=id(x,y,z);
        return i>=0&&cl[i];
    }

    public static void main(String[] a)throws Exception {
        long T=System.currentTimeMillis();
        SharedConstants.tryDetectVersion();
        Bootstrap.bootStrap();
        Path w=Path.of(a[0]);
        List<String> pl=Files.readAllLines(w.resolve("pal.txt"));
        int n=pl.size();
        lo=new float[n];
        hi=new float[n];
        cl=new boolean[n];
        wa=new boolean[n];
        boolean[] bed=new boolean[n],chest=new boolean[n];
        for(int i=0;i<n;i++) {
            String l=pl.get(i);
            BlockState s=ControleBlocs.parse(l);
            String m=l.substring(10,l.indexOf('['));
            var sh=s.getCollisionShape(EmptyBlockGetter.INSTANCE,BlockPos.ZERO);
            boolean pass=sh.isEmpty()||(m.endsWith("_door")&&!m.startsWith("iron"))||m.endsWith("fence_gate")||(m.endsWith("trapdoor")&&!m.startsWith("iron"))||m.equals("ladder");
            if(!pass) {
                lo[i]=(float)sh.min(Direction.Axis.Y);
                hi[i]=(float)sh.max(Direction.Axis.Y);
                if(m.endsWith("_stairs")||m.endsWith("lectern")||m.endsWith("campfire")&&false)hi[i]=1;
            }
            cl[i]=m.equals("ladder")||m.equals("vine");
            wa[i]=m.equals("water")||m.equals("lava");
            bed[i]=m.endsWith("_bed")&&l.contains("part=head");
            chest[i]=m.equals("chest");
        }
        A=ByteBuffer.wrap(Files.readAllBytes(w.resolve("a.bin"))).order(ByteOrder.LITTLE_ENDIAN).asShortBuffer();
        NY=A.capacity()/NX/NZ;
        int[] lab=new int[NX*NZ],TT=new int[NX*NZ];
        ByteBuffer.wrap(Files.readAllBytes(w.resolve("lab.bin"))).order(ByteOrder.LITTLE_ENDIAN).asIntBuffer().get(lab);
        ByteBuffer.wrap(Files.readAllBytes(w.resolve("T.bin"))).order(ByteOrder.LITTLE_ENDIAN).asIntBuffer().get(TT);
        BitSet seen=new BitSet(NX*NZ*NY);
        int[] q=new int[1<<24];
        int h=0,t=0;
        int sx=Integer.parseInt(a[1])-X0,sy=Integer.parseInt(a[2])-Y0,sz=Integer.parseInt(a[3])-Z0;
        int s0=(sy*NZ+sz)*NX+sx;
        seen.set(s0);
        q[t++]=s0;
        int[] D={1,0,-1,0,0,1,0,-1};
        while(h<t) {
            int c=q[h++],x=c%NX,z=c/NX%NZ,y=c/NX/NZ;
            boolean lad=clm(x,y,z)||(clm(x,y-1,z)&&flo(x,y,z)<0);
            float Y=lad?y:flo(x,y,z);
            if(Y<0)Y=y;
            if(clm(x,y,z)||clm(x,y-1,z)) {
                for(int d=-1;d<=1;d+=2) {
                    int ny=y+d;
                    boolean ok=d>0?(clm(x,y,z)&&free(x,z,ny,ny+1.8f)):(clm(x,ny,z)&&free(x,z,ny,ny+1.8f));
                    if(ok) {
                        int m=(ny*NZ+z)*NX+x;
                        if(!seen.get(m)) {
                            seen.set(m);
                            q[t++]=m;
                        }
                    }
                }
            }
            for(int d=0;d<8;d+=2) {
                int X=x+D[d],Z=z+D[d+1];
                if(X<0||Z<0||X>=NX||Z>=NZ)continue;
                for(int y2=y+2;y2>=y-3;y2--) {
                    if(y2<1)break;
                    boolean L=clm(X,y2,Z)&&y2<=y+1;
                    float Y2=flo(X,y2,Z);
                    if(Y2<0) {
                        if(!L)continue;
                        Y2=y2;
                    }
                    float dy=Y2-Y;
                    if(dy>1.25f)continue;
                    if(dy<-3.01f)break;
                    if(dy>.6f&&!free(x,z,Y2,Y2+1.8f))continue;
                    if(!free(X,Z,Y2,Math.max(Y,Y2)+1.8f))continue;
                    int m=(y2*NZ+Z)*NX+X;
                    if(!seen.get(m)) {
                        seen.set(m);
                        q[t++]=m;
                    }
                }
            }
        }
        System.out.println("CASES atteintes="+t+" en "+(System.currentTimeMillis()-T)+" ms");
        int beds=0,bo=0,che=0,co=0;
        StringBuilder mb=new StringBuilder();
        int[] hb=new int[4096],hr=new int[4096];
        for(int y=1;y<NY-1;y++)for(int z=0;z<NZ;z++)for(int x=0;x<NX;x++) {
            int i=A.get((y*NZ+z)*NX+x)&0xffff;
            if(!bed[i]&&!chest[i])continue;
            boolean r=false;
            o:for(int dy=-1;dy<=1;dy++)for(int dz=-2;dz<=2;dz++)for(int dx=-2;dx<=2;dx++) {
                int X=x+dx,Z=z+dz,Y=y+dy;
                if(X<0||Z<0||X>=NX||Z>=NZ)continue;
                if(seen.get((Y*NZ+Z)*NX+X)) {
                    r=true;
                    break o;
                }
            }
            if(bed[i]) {
                beds++;
                if(r)bo++;
                else mb.append("LIT "+(x+X0)+" "+(y+Y0)+" "+(z+Z0)+" lab="+lab[z*NX+x]+"\n");
            } else {
                che++;
                if(r)co++;
                else mb.append("COFFRE "+(x+X0)+" "+(y+Y0)+" "+(z+Z0)+" lab="+lab[z*NX+x]+"\n");
            }
        }
        System.out.println("LITS atteints "+bo+"/"+beds+"  COFFRES atteints "+co+"/"+che);
        // maisons : une case atteinte sous un toit
        Set<Integer> all=new TreeSet<>(),in=new TreeSet<>();
        Map<Integer,int[]> pos=new HashMap<>();
        for(int z=0;z<NZ;z++)for(int x=0;x<NX;x++) {
            int l=lab[z*NX+x];
            if(l<=0)continue;
            all.add(l);
            pos.putIfAbsent(l,new int[]{x+X0,z+Z0});
            if(in.contains(l))continue;
            int g=TT[z*NX+x]-Y0+1;
            for(int y=Math.max(1,g-2);y<Math.min(NY,g+3);y++)if(seen.get((y*NZ+z)*NX+x)) {
                boolean roof=false;
                for(int k=y+2;k<Math.min(NY,y+8);k++) {
                    if(hi[id(x,k,z)]>0) {
                        roof=true;
                        break;
                    }
                }
                if(roof) {
                    in.add(l);
                    break;
                }
            }
        }
        System.out.println("MAISONS accessibles "+in.size()+"/"+all.size());
        for(int l:all)if(!in.contains(l))mb.append("MAISON "+l+" "+Arrays.toString(pos.get(l))+"\n");
        for(String l:Files.readAllLines(w.resolve("sites.txt"))) {
            if(l.isBlank())continue;
            String[] p=l.split(" ",4);
            int x=Integer.parseInt(p[0])-X0,y=Integer.parseInt(p[1])-Y0,z=Integer.parseInt(p[2])-Z0;
            boolean r=false;
            int R=p[3].startsWith("Ferme")?6:3;
            for(int dy=-1;dy<=1&&!r;dy++)for(int dz=-R;dz<=R&&!r;dz++)for(int dx=-R;dx<=R&&!r;dx++) {
                int X=x+dx,Z=z+dz,Y=y+dy;
                if(X>=0&&Z>=0&&X<NX&&Z<NZ&&Y>=0&&Y<NY&&seen.get((Y*NZ+Z)*NX+X))r=true;
            }
            System.out.println((r?"  ok  ":"  NON ")+l);
        }
        Files.writeString(w.resolve("manque.txt"),mb.toString());
        byte[] s=new byte[NX*NZ];
        for(int c=seen.nextSetBit(0);c>=0;c=seen.nextSetBit(c+1)) {
            int o=c%(NX*NZ);
            if(s[o]<100)s[o]++;
        }
        Files.write(w.resolve("vu.bin"),s);
        Files.write(w.resolve("vu3.bin"),seen.toByteArray());
        System.out.flush();
        Runtime.getRuntime().halt(0);
    }
}
