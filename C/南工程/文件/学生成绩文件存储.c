#include <stdio.h>
int main()
{
    FILE *fp;
    char *filename = "STUDENT.DAT";
    float scores[10][3];
    char *subjects[] = {"��ѧ", "����", "Ӣ��"};
    int i, j;
    fp = fopen(filename, "w");
    if (fp == NULL)
    {
        printf("�޷����ļ� %s\n", filename);
        return 1;
    }
    for (i = 0; i < 10; i++)
    {
        printf("ѧ��%d�ĳɼ���", i + 1);
        for (j = 0; j < 3; j++)
        {
            scanf("%f", &scores[i][j]);
        }
        fprintf(fp, "ѧ��%d: ", i + 1);
        for (j = 0; j < 3; j++)
        {
            fprintf(fp, "%s=%.2f ", subjects[j], scores[i][j]);
        }
        fprintf(fp, "\n");
    }
    fclose(fp);
    fp = fopen(filename, "r");
    if (fp == NULL)
    {
        printf("�޷����ļ� %s ���ж�ȡ\n", filename);
        return 1;
    }
    for (i = 0; i < 10; i++)
    {
        for (j = 0; j < 3; j++)
        {
            scores[i][j] = 0.0;
        }
    }
    i = 0;
    while (i < 10)
    {
        fscanf(fp, "%f %f %f", &scores[i][0], &scores[i][1], &scores[i][2]);
        i++;
    }
    fclose(fp);
    return 0;
}