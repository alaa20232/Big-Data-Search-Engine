package org.example;

import java.io.IOException;
import java.net.URLDecoder;
import java.util.Arrays;
import java.util.HashSet;
import org.apache.hadoop.io.LongWritable;
import org.apache.hadoop.io.Text;
import org.apache.hadoop.mapreduce.Mapper;
import org.apache.hadoop.mapreduce.lib.input.FileSplit;

public class MapperIndex extends Mapper<LongWritable, Text, Text, Text> {
    private Text wordKey = new Text();
    private Text urlValue = new Text();

    // قائمة كلمات الحشو (Stop Words)
    private static final HashSet<String> STOP_WORDS = new HashSet<>(Arrays.asList(
            // إنجليزي
            "a", "an", "the", "in", "on", "at", "for", "with", "by", "of", "to", "is", "it", "this", "that", "and", "or",
            // عربي
            "من", "في", "على", "الى", "إلى", "عن", "و", "ثم", "او", "أو", "ان", "أن", "كان", "كانت", "هذا", "هذه", "التي", "الذي"
    ));

    @Override
    protected void map(LongWritable key, Text value, Context context) throws IOException, InterruptedException {
        FileSplit split = (FileSplit) context.getInputSplit();
        String rawFileName = split.getPath().getName().replace(".txt", "");

        String decodedUrl;
        try {
            decodedUrl = URLDecoder.decode(rawFileName, "UTF-8");
        } catch (Exception e) {
            decodedUrl = rawFileName;
        }
        urlValue.set(decodedUrl);

        // تنظيف النص وتوحيد الحروف
        String line = value.toString().toLowerCase()
                .replaceAll("[\u064B-\u0652]", "") // حذف التشكيل
                .replaceAll("[^a-z0-9\\s\\u0600-\\u06FF/-]", " ");

        String[] words = line.split("\\s+");

        for (String word : words) {
            // شرط: لا تكون كلمة حشو، وطولها أكبر من 1، وليست أرقاماً فقط
            if (word.length() > 1 && !STOP_WORDS.contains(word)) {
                wordKey.set(word);
                context.write(wordKey, urlValue);
            }
        }
    }
}