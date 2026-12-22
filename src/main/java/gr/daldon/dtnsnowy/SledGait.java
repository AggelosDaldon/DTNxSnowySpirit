package gr.daldon.dtnsnowy;

/** Per-dog client locomotion sampled from the sled, not passenger velocity. */
public interface SledGait {
    float dtnSnowy$phase(float partial);
    float dtnSnowy$speed(float partial);
}
