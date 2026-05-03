package org.example;

// الأسطر دي هي اللي هتشيل اللون الأحمر (الـ Imports)
import org.apache.hadoop.io.Text;
import org.apache.hadoop.mapreduce.Reducer;
import java.io.IOException;
import java.util.HashMap;
import java.util.Map;
import java.util.Iterator;

public class ReducerIndex extends Reducer<Text, Text, Text, Text> {

    private boolean firstKey = true;

    // دالة الـ setup لكتابة القوس في أول الملف خالص
    @Override
    protected void setup(Context context) throws IOException, InterruptedException {
        context.write(new Text("{\n"), new Text(""));
    }

    @Override
    protected void reduce(Text key, Iterable<Text> values, Context context)
            throws IOException, InterruptedException {

        HashMap<String, Integer> urlCounts = new HashMap<>();

        for (Text val : values) {
            String url = val.toString();
            urlCounts.put(url, urlCounts.getOrDefault(url, 0) + 1);
        }

        StringBuilder sb = new StringBuilder();



        sb.append("\n  \"").append(key.toString()).append("\": {\n");

        Iterator<Map.Entry<String, Integer>> it = urlCounts.entrySet().iterator();
        while (it.hasNext()) {
            Map.Entry<String, Integer> entry = it.next();
            sb.append("    \"").append(entry.getKey()).append("\": ").append(entry.getValue());

            if (it.hasNext()) {
                sb.append(",\n");
            } else {
                sb.append("\n");
            }
        }
        sb.append("  },");

        // كتابة الكلمة والنتائج
        context.write(new Text(sb.toString()), new Text(""));
    }

    // دالة الـ cleanup لكتابة القوس في آخر الملف خالص
    @Override
    protected void cleanup(Context context) throws IOException, InterruptedException {
        context.write(new Text("\n}"), new Text(""));
    }
}