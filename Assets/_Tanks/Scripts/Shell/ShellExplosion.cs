using System.Collections.Generic;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace Tanks.Complete
{
    public class ShellExplosion : MonoBehaviour
    {
        private bool m_HasExploded;
        private static readonly Collider[] s_OverlapBuffer = new Collider[16];
        private static readonly HashSet<TankHealth> s_DamagedTanks = new HashSet<TankHealth>();
        private static bool s_OverlapInUse;
        public LayerMask m_TankMask;                        // Used to filter what the explosion affects, this should be set to "Players".
        public ParticleSystem m_ExplosionParticles;         // Reference to the particles that will play on explosion.
        public AudioSource m_ExplosionAudio;                // Reference to the audio that will play on explosion.
        [HideInInspector] public float m_MaxLifeTime = 2f;  // The time in seconds before the shell is removed.

        // All those are hidden in inspector as they will actually come from the TankShooting scripts
        [HideInInspector] public float m_MaxDamage = 100f;                    // The amount of damage done if the explosion is centred on a tank.
        [HideInInspector] public float m_ExplosionForce = 50f;                // The amount of force added to a tank at the centre of the explosion.
        [HideInInspector] public float m_ExplosionRadius = 5f;                // The maximum distance away from the explosion tanks can be and are still affected.


        // Shells in flight, so computer players can see incoming fire and dodge it.
        public static readonly List<ShellExplosion> Active = new List<ShellExplosion>();
        public bool HasExploded => m_HasExploded;
        public Rigidbody Body { get; private set; }

        private void OnEnable()
        {
            Body = GetComponent<Rigidbody>();
            Active.Add(this);
        }

        private void OnDisable() => Active.Remove(this);

        public static void DiscardInScene(Scene scene)
        {
            // Deactivation immediately removes the shell from Active via OnDisable.
            for (int i = Active.Count - 1; i >= 0; i--)
            {
                ShellExplosion shell = Active[i];
                if (shell == null || shell.gameObject.scene != scene) continue;

                // Destroy is deferred. Guard against queued contacts in this frame.
                shell.m_HasExploded = true;
                shell.gameObject.SetActive(false);
                Destroy(shell.gameObject);
            }
        }

        private void Start ()
        {
            // If it isn't destroyed by then, destroy the shell after its lifetime.
            Destroy (gameObject, m_MaxLifeTime);
        }


        private void OnTriggerEnter (Collider other)
        {
            // Pickup and zone triggers must not detonate shells in mid-air.
            if (m_HasExploded || other.isTrigger) return;
            m_HasExploded = true;
            ApplyExplosion(other);

            // Unparent the particles from the shell.
            if (m_ExplosionParticles != null)
            {
                m_ExplosionParticles.transform.parent = null;
                m_ExplosionParticles.Play();
                ParticleSystem.MainModule mainModule = m_ExplosionParticles.main;
                Destroy (m_ExplosionParticles.gameObject, mainModule.duration);
            }

            // Play the explosion sound effect.
            if (m_ExplosionAudio != null)
            {
                if (m_ExplosionAudio.transform.IsChildOf(transform) && (m_ExplosionParticles == null || m_ExplosionAudio.transform != m_ExplosionParticles.transform))
                {
                    m_ExplosionAudio.transform.parent = null;
                    float clipLen = m_ExplosionAudio.clip != null ? m_ExplosionAudio.clip.length : 1.5f;
                    Destroy(m_ExplosionAudio.gameObject, clipLen);
                }
                m_ExplosionAudio.Play();
            }

            // Destroy the shell.
            Destroy (gameObject);
        }


        private void ApplyExplosion(Collider impact)
        {
            // Damage callbacks can trigger other effects. A nested explosion gets its own buffers.
            if (s_OverlapInUse)
            {
                var nestedHits = Physics.OverlapSphere(transform.position, m_ExplosionRadius, m_TankMask);
                DamageTanks(impact, nestedHits, nestedHits.Length, new HashSet<TankHealth>());
                return;
            }

            s_OverlapInUse = true;
            try
            {
                int count = Physics.OverlapSphereNonAlloc(transform.position, m_ExplosionRadius,
                    s_OverlapBuffer, m_TankMask);
                if (count == s_OverlapBuffer.Length)
                {
                    // A full buffer may be truncated, so query all hits before applying any damage.
                    var allHits = Physics.OverlapSphere(transform.position, m_ExplosionRadius, m_TankMask);
                    DamageTanks(impact, allHits, allHits.Length, s_DamagedTanks);
                }
                else
                {
                    DamageTanks(impact, s_OverlapBuffer, count, s_DamagedTanks);
                }
            }
            finally
            {
                System.Array.Clear(s_OverlapBuffer, 0, s_OverlapBuffer.Length);
                s_DamagedTanks.Clear();
                s_OverlapInUse = false;
            }
        }

        private void DamageTanks(Collider other, Collider[] colliders, int colliderCount, HashSet<TankHealth> damaged)
        {
            // Go through all the colliders...
            for (int i = 0; i < colliderCount; i++)
            {
                // ... and find their rigidbody.
                Collider hit = colliders[i];
                if (hit == null) continue;
                Rigidbody targetRigidbody = hit.attachedRigidbody;

                // If they don't have a rigidbody, go on to the next collider.
                if (!targetRigidbody)
                    continue;

                // Find the TankHealth script associated with the rigidbody.
                TankHealth targetHealth = targetRigidbody.GetComponent<TankHealth> ();

                // If there is no TankHealth script attached to the gameobject, go on to the next collider.
                if (!targetHealth || !damaged.Add(targetHealth))
                    continue;

                var targetMovement = targetRigidbody.GetComponent<TankMovement>();
                if (targetMovement != null)
                    targetMovement.AddExplosionForce(m_ExplosionForce, transform.position, m_ExplosionRadius);

                // Calculate the amount of damage the target should take based on it's distance from the shell.
                float damage = CalculateDamage (targetRigidbody.position);

                // Armour applies only to the tank physically hit by this shell.
                // Nearby tanks retain ordinary distance-based splash damage.
                if (other.attachedRigidbody == targetRigidbody)
                {
                    var shellBody = Body;
                    Vector3 incoming = shellBody != null ? shellBody.linearVelocity : transform.forward;
                    damage *= DuelArmor.GetDirectHitMultiplier(targetRigidbody.transform,
                        other.ClosestPoint(transform.position), incoming);
                }

                // Deal this damage to the tank.
                targetHealth.TakeDamage (damage);
            }
        }

        private float CalculateDamage (Vector3 targetPosition)
        {
            // Create a vector from the shell to the target.
            Vector3 explosionToTarget = targetPosition - transform.position;

            // Calculate the distance from the shell to the target.
            float explosionDistance = explosionToTarget.magnitude;

            // Calculate the proportion of the maximum distance (the explosionRadius) the target is away.
            float relativeDistance = (m_ExplosionRadius - explosionDistance) / m_ExplosionRadius;

            // Calculate damage as this proportion of the maximum possible damage.
            float damage = relativeDistance * m_MaxDamage;

            // Make sure that the minimum damage is always 0.
            damage = Mathf.Max (0f, damage);

            return damage;
        }
    }
}
