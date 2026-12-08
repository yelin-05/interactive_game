package com.example.score.entity;

import java.io.Serializable;

/**
 * 成绩实体类，对应 score 表。
 */
public class Score implements Serializable {

    private static final long serialVersionUID = 1L;

    private int id;
    private String studentNo;
    private String courseName;
    private double score;

    public Score() {
    }

    public Score(String studentNo, String courseName, double score) {
        this.studentNo = studentNo;
        this.courseName = courseName;
        this.score = score;
    }

    public int getId() {
        return id;
    }

    public void setId(int id) {
        this.id = id;
    }

    public String getStudentNo() {
        return studentNo;
    }

    public void setStudentNo(String studentNo) {
        this.studentNo = studentNo;
    }

    public String getCourseName() {
        return courseName;
    }

    public void setCourseName(String courseName) {
        this.courseName = courseName;
    }

    public double getScore() {
        return score;
    }

    public void setScore(double score) {
        this.score = score;
    }

    /**
     * 页面展示用：85.0 显示成 85，88.5 原样显示。
     * 直接在 JSP 里输出 double 会带 ".0"，这个属性免去在页面里写格式化的逻辑。
     */
    public String getScoreText() {
        if (score == Math.floor(score) && !Double.isInfinite(score)) {
            return String.valueOf((long) score);
        }
        return String.valueOf(score);
    }

    @Override
    public String toString() {
        return "Score{id=" + id
                + ", studentNo='" + studentNo + '\''
                + ", courseName='" + courseName + '\''
                + ", score=" + score
                + '}';
    }
}
