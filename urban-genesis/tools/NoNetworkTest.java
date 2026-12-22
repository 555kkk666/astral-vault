import java.io.InputStream;
import java.nio.file.FileSystem;
import java.nio.file.FileSystems;
import java.nio.file.Files;
import java.nio.file.Path;
import org.objectweb.asm.ClassReader;
import org.objectweb.asm.ClassVisitor;
import org.objectweb.asm.ClassWriter;
import org.objectweb.asm.MethodVisitor;
import org.objectweb.asm.Opcodes;

public class NoNetworkTest {
    public static void main(String[] args) throws Exception {
        String name = "net/minecraft/server/network/ServerConnectionListener.class";
        try (FileSystem vanilla = FileSystems.newFileSystem(Path.of(args[0]));
             InputStream input = Files.newInputStream(vanilla.getPath(name))) {
            ClassReader reader = new ClassReader(input);
            ClassWriter writer = new ClassWriter(reader, 0);
            reader.accept(new ClassVisitor(Opcodes.ASM9, writer) {
                @Override
                public MethodVisitor visitMethod(int access, String method, String descriptor, String signature, String[] exceptions) {
                    MethodVisitor mv = super.visitMethod(access, method, descriptor, signature, exceptions);
                    if (!method.equals("m_9711_") || !descriptor.equals("(Ljava/net/InetAddress;I)V")) return mv;
                    mv.visitCode();
                    mv.visitInsn(Opcodes.RETURN);
                    mv.visitMaxs(0, 3);
                    mv.visitEnd();
                    return null;
                }
            }, 0);
            Files.write(Path.of(args[1]), writer.toByteArray());
        }
    }
}
