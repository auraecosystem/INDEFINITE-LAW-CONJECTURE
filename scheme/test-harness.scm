;; R7RS-small Scheme harness for finite, bounded complexity experiments.
;; Run with: guile --r7rs scheme/test-harness.scm
;; This is not a Turing-machine complexity prover or asymptotic separation proof.

(define (make-fuel limit)
  (if (or (not (integer? limit)) (< limit 0))
      (error "fuel limit must be a non-negative integer" limit))
  (vector limit 0))
(define (fuel-used fuel) (vector-ref fuel 1))

;; Cooperative accounting: verifier code must call consume! for each abstract
;; step. It cannot preempt a non-cooperative infinite loop; use an OS timeout.
(define (run-with-fuel limit thunk)
  (let ((fuel (make-fuel limit)))
    (call-with-current-continuation
     (lambda (escape)
       (let ((consume!
              (lambda args
                (let ((cost (if (null? args) 1 (car args))))
                  (if (or (not (integer? cost)) (< cost 0))
                      (error "fuel cost must be a non-negative integer" cost))
                  (if (> (+ (fuel-used fuel) cost) limit)
                      (escape (vector 'indeterminate #f (fuel-used fuel)))
                      (begin
                        (vector-set! fuel 1 (+ (fuel-used fuel) cost))
                        #t))))))
         (let ((value (thunk consume!)))
           (vector 'completed value (fuel-used fuel))))))))

(define (make-lang name verifier-fn certificate-bound-fn)
  (vector 'language name verifier-fn certificate-bound-fn))
(define (lang-verifier language) (vector-ref language 2))
(define (lang-certificate-bound language) (vector-ref language 3))

;; Inputs and certificates are strings in this finite harness.
(define (verify-certificate language input certificate fuel-limit)
  (let ((bound ((lang-certificate-bound language) (string-length input))))
    (if (or (not (integer? bound)) (< bound 0))
        (error "certificate bound must be a non-negative integer" bound))
    (if (> (string-length certificate) bound)
        (vector 'rejected #f 0)
        (let ((run (run-with-fuel
                    fuel-limit
                    (lambda (consume!)
                      ((lang-verifier language) input certificate consume!)))))
          (if (eq? (vector-ref run 0) 'indeterminate)
              run
              (vector 'completed (and (vector-ref run 1) #t)
                      (vector-ref run 2)))))))

(define (make-karp-reduction name source target map-input map-witness witness-bound-fn)
  (vector 'karp-reduction name source target map-input map-witness witness-bound-fn))
(define (reduction-source reduction) (vector-ref reduction 2))
(define (reduction-target reduction) (vector-ref reduction 3))
(define (reduction-map-input reduction) (vector-ref reduction 4))
(define (reduction-map-witness reduction) (vector-ref reduction 5))
(define (reduction-witness-bound reduction) (vector-ref reduction 6))

;; Finite tests only: membership predicates are supplied as test oracles.
;; source-witnesses is an alist from input string to source certificate.
(define (check-karp-reduction reduction inputs source-member? target-member?
                              source-witnesses fuel-limit)
  (let loop ((xs inputs) (checks 0))
    (if (null? xs)
        (vector 'passed checks)
        (let* ((x (car xs))
               ;; The mapping operation is charged one abstract step. Real
               ;; experiments should replace this with an explicit cost model.
               (mapped-run
                (run-with-fuel
                 fuel-limit
                 (lambda (consume!)
                   (consume!)
                   ((reduction-map-input reduction) x)))))
          (if (eq? (vector-ref mapped-run 0) 'indeterminate)
              (vector 'indeterminate 'input-mapping x)
              (let* ((fx (vector-ref mapped-run 1))
                     (equivalent
                      (eq? (and (source-member? x) #t)
                           (and (target-member? fx) #t))))
                (if (not equivalent)
                    (vector 'failed 'membership-equivalence x fx)
                    (let ((w (assoc x source-witnesses)))
                      (if (and w (source-member? x))
                          (let* ((source-check
                                  (verify-certificate
                                   (reduction-source reduction) x (cdr w)
                                   fuel-limit))
                                 (mapped-run
                                  (run-with-fuel
                                   fuel-limit
                                   (lambda (consume!)
                                     (consume!)
                                     ((reduction-map-witness reduction)
                                      x (cdr w)))))
                                 (bound
                                  ((reduction-witness-bound reduction)
                                   (string-length x))))
                            (cond
                             ((eq? (vector-ref source-check 0) 'indeterminate)
                              (vector 'indeterminate 'source-witness x))
                             ((not (vector-ref source-check 1))
                              (vector 'failed 'source-witness x))
                             ((eq? (vector-ref mapped-run 0) 'indeterminate)
                              (vector 'indeterminate 'witness-mapping x))
                             ((> (string-length (vector-ref mapped-run 1)) bound)
                              (vector 'failed 'witness-size-bound x bound))
                             (else
                              (let ((target-check
                                     (verify-certificate
                                      (reduction-target reduction) fx
                                      (vector-ref mapped-run 1) fuel-limit)))
                                (cond
                                 ((eq? (vector-ref target-check 0) 'indeterminate)
                                  (vector 'indeterminate 'target-witness x))
                                 ((not (vector-ref target-check 1))
                                  (vector 'failed 'witness-lifting x fx))
                                 (else (loop (cdr xs) (+ checks 3))))))))
                          (loop (cdr xs) (+ checks 1)))))))))))
;; Construct a bounded reduction-based decider for A from a decider for B.
;; The target decider receives (input consume!) and must return a Boolean.
(define (lift-decider reduction target-decider fuel-limit)
  (lambda (input)
    (run-with-fuel
     fuel-limit
     (lambda (consume!)
       (consume!)
       (let ((mapped ((reduction-map-input reduction) input)))
         (consume!)
         (target-decider mapped consume!))))))

;; Oracle fixtures are explicit and are never consulted implicitly.
(define (make-oracle table) (vector 'oracle table))
(define (oracle-query oracle query)
  (let ((entry (assoc query (vector-ref oracle 1))))
    (if entry (cdr entry) 'unknown)))

(define (assert label condition)
  (if condition
      (begin (display "ok: ") (display label) (newline))
      (error "assertion failed" label)))

(define (run-tests)
  (define even-language
    (make-lang
     'even-zero-count
     (lambda (input cert consume!)
       (consume! (+ 1 (string-length input)))
       (and (= (string-length input) (string-length cert))
            (even? (string-length cert))))
     (lambda (n) n)))
  (define identity-reduction
    (make-karp-reduction 'identity even-language even-language
                         (lambda (x) x) (lambda (x witness) witness)
                         (lambda (n) n)))
  (assert "valid certificate accepted"
          (eq? (vector-ref
                (verify-certificate even-language "00" "00" 10) 1) #t))
  (assert "invalid certificate rejected"
          (eq? (vector-ref
                (verify-certificate even-language "00" "0" 10) 1) #f))
  (assert "step exhaustion is indeterminate"
          (eq? (vector-ref
                (verify-certificate even-language "0000" "0000" 2) 0)
               'indeterminate))
  (assert "certificate bound enforced"
          (eq? (vector-ref
                (verify-certificate even-language "00" "000" 10) 0)
               'rejected))
  (assert "finite Karp reduction and witness lifting"
          (eq? (vector-ref
                (check-karp-reduction
                 identity-reduction '("" "0" "00" "000")
                 (lambda (x) (even? (string-length x)))
                 (lambda (x) (even? (string-length x)))
                 (list (cons "" "") (cons "00" "00")) 10)
                0)
               'passed))
  (assert "oracle answers remain explicit"
          (and (eq? (oracle-query
                     (make-oracle (list (cons 'q1 'yes))) 'q1) 'yes)
               (eq? (oracle-query
                     (make-oracle (list (cons 'q1 'yes))) 'q2) 'unknown)))
  (display "All Scheme harness checks passed.") (newline))
(run-tests)
