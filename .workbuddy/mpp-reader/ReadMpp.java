import org.mpxj.*;
import org.mpxj.mpp.MPPReader;

import java.io.File;
import java.io.PrintWriter;
import java.nio.charset.StandardCharsets;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.List;

public class ReadMpp {
    private static final DateTimeFormatter DT = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm");

    private static String dt(LocalDateTime value) {
        return value == null ? "" : DT.format(value);
    }

    private static String duration(Duration value) {
        if (value == null) return "";
        return value.getDuration() + " " + value.getUnits();
    }

    public static void main(String[] args) throws Exception {
        if (args.length < 1) {
            System.err.println("usage: ReadMpp <file.mpp>");
            return;
        }
        try (PrintWriter out = new PrintWriter(args[1], StandardCharsets.UTF_8)) {
            ProjectFile project = new MPPReader().read(new File(args[0]));
            ProjectProperties pp = project.getProjectProperties();

            out.println("=== 项目属性 ===");
            out.println("项目标题: " + pp.getProjectTitle());
            out.println("主题: " + pp.getSubject());
            out.println("作者: " + pp.getAuthor());
            out.println("公司: " + pp.getCompany());
            out.println("经理: " + pp.getManager());
            out.println("类别: " + pp.getCategory());
            out.println("关键词: " + pp.getKeywords());
            out.println("备注: " + pp.getComments());
            out.println("开始时间: " + dt(pp.getStartDate()));
            out.println("完成时间: " + dt(pp.getFinishDate()));
            out.println("排程方式: " + pp.getScheduleFrom());
            out.println("每天工时(分钟): " + pp.getMinutesPerDay());
            out.println("每月工作天数: " + pp.getDaysPerMonth());
            out.println("默认开始时间: " + pp.getDefaultStartTime());
            out.println("默认日历: " + (pp.getDefaultCalendar() == null ? "" : pp.getDefaultCalendar().getName()));
            out.println();

            out.println("=== 任务列表 ===");
            out.println("ID\t唯一ID\tWBS\t层级\t名称\t开始\t完成\t工期\t完成%\t摘要\t里程碑\t关键\t资源\t前置任务\t约束\t约束日期\t备注");
            for (Task t : project.getTasks()) {
                if (t == null) continue;
                out.print(t.getID() + "\t" + t.getUniqueID() + "\t" + safe(t.getOutlineNumber()) + "\t"
                        + t.getOutlineLevel() + "\t" + safe(t.getName()) + "\t" + dt(t.getStart()) + "\t"
                        + dt(t.getFinish()) + "\t" + duration(t.getDuration()) + "\t"
                        + t.getPercentageComplete() + "\t" + t.getSummary() + "\t" + t.getMilestone() + "\t"
                        + t.getCritical() + "\t" + safe(t.getResourceNames()) + "\t");

                List<Relation> preds = t.getPredecessors();
                if (preds != null) {
                    for (int i = 0; i < preds.size(); i++) {
                        Relation r = preds.get(i);
                        if (i > 0) out.print(";");
                        Task p = r.getPredecessorTask();
                        out.print(p == null ? "?" : p.getID() + ":" + r.getType() + ":" + duration(r.getLag()));
                    }
                }
                out.print("\t" + t.getConstraintType() + "\t" + dt(t.getConstraintDate()) + "\t"
                        + safe(t.getNotes()).replace("\n", "\\n"));
                out.println();
            }
            out.println();

            out.println("=== 任务关系 ===");
            out.println("前驱ID\t前驱名称\t后继ID\t后继名称\t关系类型\t延迟");
            for (Relation r : project.getRelations()) {
                Task p = r.getPredecessorTask();
                Task s = r.getSuccessorTask();
                out.println((p == null ? "" : p.getID()) + "\t" + (p == null ? "" : safe(p.getName())) + "\t"
                        + (s == null ? "" : s.getID()) + "\t" + (s == null ? "" : safe(s.getName())) + "\t"
                        + r.getType() + "\t" + duration(r.getLag()));
            }
            out.println();

            out.println("=== 资源列表 ===");
            out.println("ID\t唯一ID\t名称\t类型\t缩写\t组\t最大单位\t标准费率\t邮箱\t备注");
            for (Resource r : project.getResources()) {
                if (r == null) continue;
                out.println(r.getID() + "\t" + r.getUniqueID() + "\t" + safe(r.getName()) + "\t" + r.getType() + "\t"
                        + safe(r.getInitials()) + "\t" + safe(r.getGroup()) + "\t" + r.getMaxUnits() + "\t"
                        + (r.getStandardRate() == null ? "" : r.getStandardRate().toString()) + "\t"
                        + safe(r.getEmailAddress()) + "\t" + safe(r.getNotes()));
            }
            out.println();

            out.println("=== 资源分配 ===");
            out.println("任务ID\t任务名称\t资源ID\t资源名称\t单位\t工时\t开始\t完成");
            for (ResourceAssignment a : project.getResourceAssignments()) {
                if (a == null) continue;
                Task t = a.getTask();
                Resource r = a.getResource();
                out.println((t == null ? "" : t.getID()) + "\t" + (t == null ? "" : safe(t.getName())) + "\t"
                        + (r == null ? "" : r.getID()) + "\t" + (r == null ? "" : safe(r.getName())) + "\t"
                        + a.getUnits() + "\t" + duration(a.getWork()) + "\t" + dt(a.getStart()) + "\t"
                        + dt(a.getFinish()));
            }
            out.println();

            out.println("=== 日历 ===");
            for (ProjectCalendar c : project.getCalendars()) {
                out.println("日历: " + c.getName() + " 唯一ID: " + c.getUniqueID());
            }
        }
    }

    private static String safe(String value) {
        return value == null ? "" : value.trim();
    }
}
