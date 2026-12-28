import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import net.minecraft.nbt.*;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.state.*;
import net.minecraft.core.registries.BuiltInRegistries;
import java.io.*;
import java.util.*;
public class Blocs {

    public static void main(String[] a) throws Exception {
        SharedConstants.tryDetectVersion();
        Bootstrap.bootStrap();
        PrintStream o=new PrintStream(new FileOutputStream(a[0]));
        for (Block b: BuiltInRegistries.BLOCK) {
            StringBuilder s=new StringBuilder(BuiltInRegistries.BLOCK.getKey(b).toString());
            BlockState d=b.defaultBlockState();
            for (var p: b.getStateDefinition().getProperties()) {
                s.append("|").append(p.getName()).append("=").append(def(d,p)).append(":");
                for (var v: p.getPossibleValues()) s.append(nm(p,v)).append(",");
            }
            s.append("|#").append(d.isSolidRender()?"S":"-");
            o.println(s);
        }
        o.close();
    }

    static <T extends Comparable<T>> String def(BlockState d, net.minecraft.world.level.block.state.properties.Property<T> p) {
        return p.getName(d.getValue(p));
    }

    @SuppressWarnings("unchecked") static <T extends Comparable<T>> String nm(net.minecraft.world.level.block.state.properties.Property<T> p, Object v) {
        return p.getName((T)v);
    }
}
