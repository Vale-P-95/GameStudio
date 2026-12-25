// PROTOTYPE - NOT FOR PRODUCTION
// LD_PRELOAD shim: Godot believes that lavapipe runs in real time.
// The clock of the engine (CLOCK_MONOTONIC_RAW, used by nothing else) runs SLOW_WORLD times slower and never
// goes past SLOW_WORLD_LIMIT (microseconds), which demo.gd moves by 1/60 s a frame: a slow draw stops time.
// The texture thread reads from a disk of SLOW_WORLD_DISK MB/s, and sleeps, on that same clock.
// gcc -O2 -shared -fPIC -o /tmp/slow_world.so slow_world.c -ldl -lpthread
#define _GNU_SOURCE
#include <dlfcn.h>
#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/prctl.h>
#include <time.h>

static double factor(void) {
	static double value = 0;
	if (value == 0) {
		const char *text = getenv("SLOW_WORLD");
		value = text ? atof(text) : 1;
	}
	return value;
}

static int on_texture_thread(void) {
	char name[16] = "";
	prctl(PR_GET_NAME, name);
	return strcmp(name, "TexStreaming IO") == 0;
}

static double engine_time(void) {
	static int (*real)(clockid_t, struct timespec *);
	static pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER;
	static double last = 0, now = 1000;  // Godot counts from its first call: its zero is second 1000.
	struct timespec time;
	pthread_mutex_lock(&lock);
	if (!real) {
		real = dlsym(RTLD_NEXT, "clock_gettime");
	}
	real(CLOCK_MONOTONIC_RAW, &time);
	double seconds = time.tv_sec + time.tv_nsec * 1e-9;
	double next = last == 0 ? now : now + (seconds - last) / factor();
	const char *limit = getenv("SLOW_WORLD_LIMIT");
	if (limit && *limit && next > atof(limit) * 1e-6) {
		double top = atof(limit) * 1e-6;
		next = top > now ? top : now;
	}
	last = seconds;
	now = next;
	pthread_mutex_unlock(&lock);
	return next;
}

int clock_gettime(clockid_t id, struct timespec *out) {
	static int (*real)(clockid_t, struct timespec *);
	if (id == CLOCK_MONOTONIC_RAW) {
		double seconds = engine_time();
		out->tv_sec = (time_t)seconds;
		out->tv_nsec = (long)((seconds - out->tv_sec) * 1e9);
		return 0;
	}
	if (!real) {
		real = dlsym(RTLD_NEXT, "clock_gettime");
	}
	return real(id, out);
}

static int (*real_sleep)(const struct timespec *, struct timespec *);

static void sleep_slow(double seconds) {
	double end = engine_time() + seconds;
	struct timespec nap = { 0, 1000000 };
	while (engine_time() < end) {
		real_sleep(&nap, NULL);
	}
}

int nanosleep(const struct timespec *request, struct timespec *left) {
	if (!real_sleep) {
		real_sleep = dlsym(RTLD_NEXT, "nanosleep");
	}
	if (!on_texture_thread()) {
		return real_sleep(request, left);
	}
	sleep_slow(request->tv_sec + request->tv_nsec * 1e-9);
	return 0;
}

size_t fread(void *data, size_t size, size_t count, FILE *file) {
	static size_t (*real)(void *, size_t, size_t, FILE *);
	if (!real) {
		real = dlsym(RTLD_NEXT, "fread");
		real_sleep = dlsym(RTLD_NEXT, "nanosleep");
	}
	size_t result = real(data, size, count, file);
	const char *disk = getenv("SLOW_WORLD_DISK");
	if (disk && atof(disk) > 0 && size * count > 4096 && on_texture_thread()) {
		sleep_slow(size * result / (atof(disk) * 1e6));
	}
	return result;
}
