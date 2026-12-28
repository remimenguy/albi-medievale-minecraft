import java.nio.*;
import java.nio.file.*;
import java.util.*;
import java.lang.reflect.*;
import net.minecraft.*;
import net.minecraft.util.Util;
import net.minecraft.server.*;
import net.minecraft.server.level.*;
import net.minecraft.core.*;
import net.minecraft.core.registries.*;
import net.minecraft.world.level.storage.*;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.state.*;
import net.minecraft.world.level.block.state.properties.*;
import net.minecraft.server.packs.repository.*;
import net.minecraft.gametest.framework.GameTestServer;
import net.minecraft.commands.Commands;
import net.minecraft.server.permissions.LevelBasedPermissionSet;
public class ControleBlocs {
    static int X0=-48,Z0=-48,NX=1008,NZ=1216;
    static final int Y0=48;
    static int NY;

    static Object call(Object o,Class<?> c,String n,Class<?>[] t,Object... a)throws Exception {
        Method m=c.getDeclaredMethod(n,t);
        m.setAccessible(true);
        return m.invoke(o,a);
    }

    @SuppressWarnings({"unchecked","rawtypes"}) static BlockState with(BlockState s,Property p,String v) {
        Optional o=p.getValue(v);
        if(o.isEmpty())throw new RuntimeException("valeur "+p+"="+v);
        return (BlockState)s.setValue(p,(Comparable)o.get());
    }

    static BlockState parse(String l) {
        int b=l.indexOf('[');
        String n=l.substring(0,b),pp=l.substring(b+1,l.length()-1);
        BlockState s=BuiltInRegistries.BLOCK.getValue(net.minecraft.resources.Identifier.parse(n)).defaultBlockState();
        if(!pp.isEmpty())for(String kv:pp.split(",")) {
            String[] e=kv.split("=");
            s=with(s,Objects.requireNonNull(s.getBlock().getStateDefinition().getProperty(e[0]),n+" "+kv),e[1]);
        }
        return s;
    }

    public static void main(String[] a)throws Exception {
        if(a.length>5) {
            X0=Integer.parseInt(a[5]);
            Z0=Integer.parseInt(a[6]);
            NX=Integer.parseInt(a[7]);
            NZ=Integer.parseInt(a[8]);
        }
        long T=System.currentTimeMillis();
        SharedConstants.tryDetectVersion();
        Bootstrap.bootStrap();
        Path w=Path.of(a[2]);
        int part=Integer.parseInt(a[3]),parts=Integer.parseInt(a[4]);
        List<String> pl=Files.readAllLines(w.resolve("pal.txt"));
        BlockState[] P=new BlockState[pl.size()];
        for(int i=0;i<P.length;i++)P[i]=parse(pl.get(i));
        ShortBuffer A=ByteBuffer.wrap(Files.readAllBytes(w.resolve("a.bin"))).order(ByteOrder.LITTLE_ENDIAN).asShortBuffer();
        NY=A.capacity()/NX/NZ;
        var src=LevelStorageSource.createDefault(Path.of(a[0]));
        var acc=src.createAccess(a[1]);
        var sum=acc.fixAndGetSummary();
        if(part==0)System.out.println("RESUME nom="+sum.getLevelName()+" mode="+sum.getGameMode()+" version="+sum.getWorldVersionName()+" desactive="+sum.isDisabled()+" compatible="+sum.isCompatible());
        var dyn=acc.getUnfixedDataTag(false);
        PackRepository pr=ServerPacksSource.createPackRepository(acc);
        var pc=LevelStorageSource.getPackConfig(dyn,pr,false);
        var ic=new WorldLoader.InitConfig(pc,Commands.CommandSelection.INTEGRATED,LevelBasedPermissionSet.GAMEMASTER);
        WorldStem stem=Util.blockUntilDone(ex->WorldLoader.load(ic,c-> {
            var reg=c.datapackDimensions().lookupOrThrow(Registries.LEVEL_STEM);
            var ld=LevelStorageSource.getLevelDataAndDimensions(acc,dyn,c.dataConfiguration(),reg,c.datapackWorldRegistries());
            return new WorldLoader.DataLoadOutput<>(ld.worldDataAndGenSettings(),ld.dimensions().dimensionsRegistryAccess());
        },WorldStem::new,Util.backgroundExecutor(),ex)).get();
        Constructor<?> k=GameTestServer.class.getDeclaredConstructors()[0];
        k.setAccessible(true);
        MinecraftServer s=(MinecraftServer)k.newInstance(Thread.currentThread(),acc,pr,stem,Optional.empty(),false,1);
        call(s,GameTestServer.class,"initServer",new Class<?>[]{});
        ServerLevel L=s.overworld();
        if(part==0)System.out.println("MONDE charge en "+(System.currentTimeMillis()-T)+" ms, apparition="+L.getRespawnData());
        int cx0=X0>>4,cz0=Z0>>4,ncx=NX/16,ncz=NZ/16;
        long same=0,diff=0;
        int unst=0,forme=0,nch=0;
        Map<String,Integer> why=new TreeMap<>(),et=new TreeMap<>(),bt=new TreeMap<>();
        StringBuilder fix=new StringBuilder();
        boolean[] tst=new boolean[P.length];
        for(int i=0;i<P.length;i++)tst[i]=!P[i].isAir()&&!(P[i].isSolidRender()&&P[i].getBlock().getClass()==Block.class);
        int za=ncz*part/parts,zb=ncz*(part+1)/parts;
        for(int bz=za;bz<zb;bz+=4)for(int bx=0;bx<ncx;bx+=9) {
            int ex=Math.min(ncx,bx+9),ez=Math.min(zb,bz+4);
            for(int x=bx;x<ex;x++)for(int z=bz;z<ez;z++)L.setChunkForced(cx0+x,cz0+z,true);
            for(int i=0;i<4;i++) {
                L.getChunkSource().tick(()->true,false);
                while(L.getChunkSource().pollTask()) {
                }
            }
            for(int x=bx;x<ex;x++)for(int z=bz;z<ez;z++) {
                var c=L.getChunk(cx0+x,cz0+z);
                nch++;
                for(var e:c.getBlockEntities().values())bt.merge(BuiltInRegistries.BLOCK_ENTITY_TYPE.getKey(e.getType()).toString(),1,Integer::sum);
                for(int y=0;y<NY;y++) {
                    var sec=c.getSection(c.getSectionIndex(Y0+y));
                    for(int j=0;j<16;j++) {
                        int o=(y*NZ+z*16+j)*NX+x*16;
                        for(int i=0;i<16;i++) {
                            int id=A.get(o+i)&0xffff;
                            BlockState st=sec.getBlockState(i,(Y0+y)&15,j);
                            if(st==P[id])same++;
                            else {
                                diff++;
                                why.merge("DIFF "+P[id]+" -> "+st,1,Integer::sum);
                            }
                            if(tst[id]) {
                                BlockPos q=new BlockPos((cx0+x)*16+i,Y0+y,(cz0+z)*16+j);
                                if(i==0||i==15||j==0||j==15) {
                                    int gx=x*16+i,gz=z*16+j;
                                    if((i==0&&x==bx)||(i==15&&x==ex-1)||(j==0&&z==bz)||(j==15&&z==ez-1)) {
                                        boolean in=gx>0&&gx<NX-1&&gz>0&&gz<NZ-1;
                                        if(!in)continue;
                                    }
                                }
                                if(!st.canSurvive(L,q)) {
                                    unst++;
                                    why.merge("INSTABLE "+st.getBlock(),1,Integer::sum);
                                    if(unst<=12)System.out.println("  INSTABLE "+q.toShortString()+" "+st);
                                    fix.append("I "+q.getX()+" "+q.getY()+" "+q.getZ()+" "+BuiltInRegistries.BLOCK.getKey(st.getBlock())+"\n");
                                } else {
                                    BlockState u=Block.updateFromNeighbourShapes(st,L,q);
                                    if(u!=st) {
                                        forme++;
                                        why.merge("FORME "+BuiltInRegistries.BLOCK.getKey(st.getBlock()),1,Integer::sum);
                                        fix.append("F "+q.getX()+" "+q.getY()+" "+q.getZ()+" "+BuiltInRegistries.BLOCK.getKey(u.getBlock())+" "+u+"\n");
                                    }
                                }
                            }
                        }
                    }
                }
            }
            for(int x=bx;x<ex;x++)for(int z=bz;z<ez;z++)L.waitForEntities(new net.minecraft.world.level.ChunkPos(cx0+x,cz0+z),0);
            for(var e:L.getAllEntities()) {
                int gx=(e.getBlockX()>>4)-cx0,gz=(e.getBlockZ()>>4)-cz0;
                if(gx>=bx&&gx<ex&&gz>=bz&&gz<ez)et.merge(BuiltInRegistries.ENTITY_TYPE.getKey(e.getType()).toString(),1,Integer::sum);
            }
            for(int x=bx;x<ex;x++)for(int z=bz;z<ez;z++)L.setChunkForced(cx0+x,cz0+z,false);
        }
        System.out.println("PARTIE "+part+" chunks="+nch+" identiques="+same+" differents="+diff+" instables="+unst+" formes="+forme+" duree="+(System.currentTimeMillis()-T)+" ms");
        why.entrySet().stream().sorted((p,q)->q.getValue()-p.getValue()).limit(22).forEach(e->System.out.println("  "+e.getValue()+"x "+e.getKey()));
        System.out.println("  ENTITES "+et);
        System.out.println("  BLOCS-ENTITES "+bt);
        Files.writeString(w.resolve("fix"+part+".txt"),fix.toString());
        System.out.flush();
        Runtime.getRuntime().halt(0);
    }
}
