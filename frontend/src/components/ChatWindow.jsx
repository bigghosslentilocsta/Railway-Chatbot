import { motion } from "framer-motion";

const bubbleVariants = {
  hidden: { opacity: 0, y: 10 },
  visible: { opacity: 1, y: 0 },
};

export default function ChatWindow({ messages }) {
  const cleanContent = (content) => {
    return content.replace(/<think>.*?<\/think>/gs, "").trim();
  };

  return (
    <div className="flex-1 glass rounded-2xl p-4 md:p-6 overflow-auto">
      <div className="space-y-4">
        {messages.map((m, idx) => (
          <motion.div
            key={idx}
            variants={bubbleVariants}
            initial="hidden"
            animate="visible"
            transition={{ duration: 0.25 }}
            className={`max-w-[85%] rounded-2xl px-4 py-3 text-sm leading-relaxed ${
              m.role === "user"
                ? "ml-auto bg-owl-500/20 border border-owl-500/40"
                : "bg-white/10 border border-white/10"
            }`}
          >
            <div className="text-white/90 whitespace-pre-wrap">{cleanContent(m.content)}</div>
          </motion.div>
        ))}
      </div>
    </div>
  );
}
