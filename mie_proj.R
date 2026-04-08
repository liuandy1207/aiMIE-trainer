library(tidyr)
library(dplyr)
library(tidyverse)
library(ggplot2)

raw_data <- read.csv("/Users/anitadu/Downloads/results.csv")
str(raw_data) ## show data types

## convert all int to num data type
raw_data$time <- as.numeric(raw_data$time)
raw_data$accuracy <- as.numeric(raw_data$accuracy)
raw_data$miss_rate <- as.numeric(raw_data$miss_rate)
raw_data$misses <- as.numeric(raw_data$misses)
raw_data$total_shots <- as.numeric(raw_data$total_shots)
raw_data$avg_shot_time <- as.numeric(raw_data$avg_shot_time)
raw_data$age <- as.numeric(raw_data$age)
raw_data$sleep_hrs <- as.numeric(raw_data$sleep_hrs)
raw_data$gaming_hrs <- as.numeric(raw_data$gaming_hrs)

# create a new data frame with the residuals
data_long <- raw_data %>%
  group_by(mode) %>%
  mutate(accuracy_resid = residuals(lm(accuracy ~ 1)),
         avg_shot_time_resid = residuals(lm(avg_shot_time ~ 1)))

## -------------- QQ -------------- 
# create QQ-plots for accuracy
ggplot(data_long, aes(sample = accuracy_resid)) +
  stat_qq() +
  stat_qq_line() +
  facet_wrap(~ mode) +
  labs(x = "Theoretical Quantiles", y = "Sample Quantiles", title = "QQ-plots for Accuracy")

# create QQ-plots for average shot time
ggplot(data_long, aes(sample = avg_shot_time_resid)) +
  stat_qq() +
  stat_qq_line() +
  facet_wrap(~ mode) +
  labs(x = "Theoretical Quantiles", y = "Sample Quantiles", title = "QQ-plots for Average Shot Time")

## -------------- separate / merge data --------------
baseline_data <- raw_data[raw_data$mode == "baseline", ]
metronome_data <- raw_data[raw_data$mode == "metronome", ]
timer_data <- raw_data[raw_data$mode == "timer", ]

metronome_data <- merge(baseline_data, metronome_data, by = "name") %>%
  rename(time_baseline = time.x, accuracy_baseline = accuracy.x, miss_rate_baseline = miss_rate.x, misses_baseline = misses.x, 
         total_shots_baseline = total_shots.x, mode_baseline = mode.x, avg_shot_time_baseline = avg_shot_time.x, 
         time_metronome = time.y, accuracy_metronome = accuracy.y, miss_rate_metronome = miss_rate.y, misses_metronome = misses.y, 
         total_shots_metronome = total_shots.y, mode_metronome = mode.y, avg_shot_time_metronome = avg_shot_time.y) %>%
  select(-age.y, -sleep_hrs.y, -gaming_hrs.y) %>%
  rename(age = age.x, sleep_hrs = sleep_hrs.x, gaming_hrs = gaming_hrs.x)

timer_data <- merge(baseline_data, timer_data, by = "name") %>%
  rename(time_baseline = time.x, accuracy_baseline = accuracy.x, miss_rate_baseline = miss_rate.x, misses_baseline = misses.x, 
         total_shots_baseline = total_shots.x, mode_baseline = mode.x, avg_shot_time_baseline = avg_shot_time.x, 
         time_timer = time.y, accuracy_timer = accuracy.y, miss_rate_timer = miss_rate.y, misses_timer = misses.y, 
         total_shots_timer = total_shots.y, mode_timer = mode.y, avg_shot_time_timer = avg_shot_time.y) %>%
  select(-age.y, -sleep_hrs.y, -gaming_hrs.y) %>%
  rename(age = age.x, sleep_hrs = sleep_hrs.x, gaming_hrs = gaming_hrs.x)

## -------------- paired t-tests --------------
# metronome condition
t_test_speed_metronome <- t.test(metronome_data$avg_shot_time_baseline, metronome_data$avg_shot_time_metronome, paired = TRUE)
t_test_accuracy_metronome <- t.test(metronome_data$accuracy_baseline, metronome_data$accuracy_metronome, paired = TRUE)

# timer condition
t_test_speed_timer <- t.test(timer_data$avg_shot_time_baseline, timer_data$avg_shot_time_timer, paired = TRUE)
t_test_accuracy_timer <- t.test(timer_data$accuracy_baseline, timer_data$accuracy_timer, paired = TRUE)

## -------------- independent samples t-test --------------
# compare interventions
t_test_speed_interventions <- t.test(metronome_data$avg_shot_time_metronome, timer_data$avg_shot_time_timer, paired = FALSE)
t_test_accuracy_interventions <- t.test(metronome_data$accuracy_metronome, timer_data$accuracy_timer, paired = FALSE)

# print results
print("Metronome condition (paired t-test):")
print(t_test_speed_metronome)
print(t_test_accuracy_metronome)

print("Timer condition (paired t-test):")
print(t_test_speed_timer)
print(t_test_accuracy_timer)

print("Intervention comparison (independent samples t-test):")
print(t_test_speed_interventions)
print(t_test_accuracy_interventions)

## -------------- box plots --------------
# box plot for speed (avg_shot_time)
ggplot(raw_data, aes(x = mode, y = avg_shot_time, fill = mode)) +
  geom_boxplot() +
  scale_fill_manual(values = c("baseline" = "gray80", "metronome" = "skyblue", "timer" = "salmon")) +
  labs(x = "Feedback Type", y = "Average Shot Time (s)", fill = "Feedback Type") +
  ggtitle("Box Plot of Average Shot Time by Feedback Type") +
  theme_minimal() +
  theme(plot.title = element_text(hjust = 0.5, size = 16),
        axis.title = element_text(size = 14),
        axis.text = element_text(size = 12),
        legend.title = element_text(size = 14),
        legend.text = element_text(size = 12))

# box plot for accuracy
ggplot(raw_data, aes(x = mode, y = accuracy, fill = mode)) +
  geom_boxplot() +
  scale_fill_manual(values = c("baseline" = "gray80", "metronome" = "skyblue", "timer" = "salmon")) +
  labs(x = "Feedback Type", y = "Accuracy", fill = "Feedback Type") +
  ggtitle("Box Plot of Accuracy by Feedback Type") +
  theme_minimal() +
  theme(plot.title = element_text(hjust = 0.5, size = 16),
        axis.title = element_text(size = 14),
        axis.text = element_text(size = 12),
        legend.title = element_text(size = 14),
        legend.text = element_text(size = 12))

## -------------- scatter plots and speed/accuracy tradeoff --------------
# baseline
cor_baseline <- cor.test(baseline_data$avg_shot_time, baseline_data$accuracy, method = "spearman")
plot_baseline <- ggplot(baseline_data, aes(x = avg_shot_time, y = accuracy)) +
  geom_point() +
  geom_smooth(method = "lm", se = FALSE) +
  labs(x = "Average Shot Time (s)", y = "Accuracy", title = "Speed-Accuracy Tradeoff (Baseline)") +
  theme_minimal()

# timer
cor_timer <- cor.test(timer_data$avg_shot_time_timer, timer_data$accuracy_timer, method = "spearman")
plot_timer <- ggplot(timer_data, aes(x = avg_shot_time_timer, y = accuracy_timer)) +
  geom_point() +
  geom_smooth(method = "lm", se = FALSE) +
  labs(x = "Average Shot Time (s)", y = "Accuracy", title = "Speed-Accuracy Tradeoff (Timer)") +
  theme_minimal()

# metronome
cor_metronome <- cor.test(metronome_data$avg_shot_time_metronome, metronome_data$accuracy_metronome, method = "spearman")
plot_metronome <- ggplot(metronome_data, aes(x = avg_shot_time_metronome, y = accuracy_metronome)) +
  geom_point() +
  geom_smooth(method = "lm", se = FALSE) +
  labs(x = "Average Shot Time (s)", y = "Accuracy", title = "Speed-Accuracy Tradeoff (Metronome)") +
  theme_minimal()

# print correlation results
print(cor_baseline)
print(cor_timer)
print(cor_metronome)

# display plots
plot_baseline
plot_timer
plot_metronome


## -------------- finding mean and std dev --------------
# metronome vs. baseline
mean(metronome_data$avg_shot_time_baseline)
sd(metronome_data$avg_shot_time_baseline)
mean(metronome_data$avg_shot_time_metronome)
sd(metronome_data$avg_shot_time_metronome)

mean(metronome_data$accuracy_baseline)
sd(metronome_data$accuracy_baseline)
mean(metronome_data$accuracy_metronome)
sd(metronome_data$accuracy_metronome)

# timer vs. baseline
mean(timer_data$avg_shot_time_baseline)
sd(timer_data$avg_shot_time_baseline)
mean(timer_data$avg_shot_time_timer)
sd(timer_data$avg_shot_time_timer)

mean(timer_data$accuracy_baseline)
sd(timer_data$accuracy_baseline)
mean(timer_data$accuracy_timer)
sd(timer_data$accuracy_timer)

## -------------- covariates --------------
# rename columns in timer_data to match metronome_data
names(metronome_data) <- c("name", "time_baseline", "accuracy_baseline", "miss_rate_baseline", "misses_baseline", 
                       "total_shots_baseline", "mode_baseline", "avg_shot_time_baseline", "age", "sleep_hrs",
                       "gaming_hrs", "time_int", "accuracy_int", "miss_rate_int", "misses_int",
                       "total_shots_int", "mode_int", "avg_shot_time_int")
names(timer_data) <- c("name", "time_baseline", "accuracy_baseline", "miss_rate_baseline", "misses_baseline", 
                       "total_shots_baseline", "mode_baseline", "avg_shot_time_baseline", "age", "sleep_hrs",
                       "gaming_hrs", "time_int", "accuracy_int", "miss_rate_int", "misses_int",
                       "total_shots_int", "mode_int", "avg_shot_time_int")

# create a new variable for trial type (baseline or intervention)
metronome_data$trial_type <- factor(rep(c("baseline", "intervention"), each = nrow(metronome_data) / 2))
timer_data$trial_type <- factor(rep(c("baseline", "intervention"), each = nrow(timer_data) / 2))

# create a new variable for feedback type
metronome_data$feedback_type <- "metronome"
timer_data$feedback_type <- "timer"

# combine the metronome and timer datasets
combined_data <- rbind(metronome_data, timer_data)

## -------------- speed ancova --------------
# reshape data from wide to long format
combined_data_long_speed <- gather(combined_data, trial_type, avg_shot_time,
                             avg_shot_time_baseline, avg_shot_time_int,
                             factor_key = TRUE)

# update trial_type to have consistent levels
combined_data_long_speed$trial_type <- ifelse(combined_data_long_speed$trial_type == "avg_shot_time_baseline", "baseline",
                                        ifelse(combined_data_long_speed$trial_type == "avg_shot_time_int", "intervention",
                                               "intervention"))

# perform mixed-design ANCOVA with the reshaped data
ancova_speed_sleep <- aov(avg_shot_time ~ feedback_type * trial_type + sleep_hrs + Error(name/trial_type),
                    data = combined_data_long_speed)
summary(ancova_speed_sleep)

ancova_speed_gaming <- aov(avg_shot_time ~ feedback_type * trial_type + gaming_hrs + Error(name/trial_type),
                    data = combined_data_long_speed)
summary(ancova_speed_gaming)


## -------------- accuracy ancova --------------
# reshape data from wide to long format
combined_data_long_accuracy <- gather(combined_data, trial_type, accuracy,
                                      accuracy_baseline, accuracy_int,
                                      factor_key = TRUE)

# update trial_type to have consistent levels
combined_data_long_accuracy$trial_type <- ifelse(combined_data_long_accuracy$trial_type == "accuracy_baseline", "baseline",
                                              ifelse(combined_data_long_accuracy$trial_type == "accuracy_int", "intervention",
                                                     "intervention"))

# perform mixed-design ANCOVA with the reshaped data
ancova_accuracy_sleep <- aov(accuracy ~ feedback_type * trial_type + sleep_hrs + Error(name/trial_type),
                    data = combined_data_long_accuracy)
summary(ancova_accuracy_sleep)

ancova_accuracy_gaming <- aov(accuracy ~ feedback_type * trial_type + gaming_hrs + Error(name/trial_type),
                             data = combined_data_long_accuracy)
summary(ancova_accuracy_gaming)