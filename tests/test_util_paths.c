#include "test_harness.h"
#include "util_paths.h"

#include <stdio.h>
#include <string.h>
#include <sys/stat.h>

void test_content_path_falls_back_to_relative(void) {
    char path[256];
    ASSERT(util_paths_content_path("data/strings", path, sizeof path));
    ASSERT_EQ_INT(strcmp(path, "data/strings"), 0);
}

void test_content_path_rejects_invalid_args(void) {
    char path[8];
    ASSERT(!util_paths_content_path(NULL, path, sizeof path));
    ASSERT(!util_paths_content_path("", path, sizeof path));
    ASSERT(!util_paths_content_path("data/strings", NULL, sizeof path));
    ASSERT(!util_paths_content_path("data/strings", path, 0));
}

void test_content_path_rejects_too_small_buffer(void) {
    char path[4];
    ASSERT(!util_paths_content_path("data/strings", path, sizeof path));
}

void test_ensure_dir_creates_and_tolerates_existing(void) {
    const char *dir = "test_ensure_dir.tmp";
    remove(dir);
    ASSERT(util_paths_ensure_dir(dir));
    struct stat st;
    ASSERT(stat(dir, &st) == 0 && S_ISDIR(st.st_mode));
    ASSERT(util_paths_ensure_dir(dir)); /* already exists: still true */
    remove(dir);
}

void test_ensure_dir_rejects_invalid_args(void) {
    ASSERT(!util_paths_ensure_dir(NULL));
    ASSERT(!util_paths_ensure_dir(""));
}

void register_util_paths_tests(void) {
    RUN_TEST(test_content_path_falls_back_to_relative);
    RUN_TEST(test_content_path_rejects_invalid_args);
    RUN_TEST(test_content_path_rejects_too_small_buffer);
    RUN_TEST(test_ensure_dir_creates_and_tolerates_existing);
    RUN_TEST(test_ensure_dir_rejects_invalid_args);
}
